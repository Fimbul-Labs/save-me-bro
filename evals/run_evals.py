"""Run the save-me-bro eval scenarios against Claude Haiku and judge them.

The model under test is Claude Haiku, run through the `claude` command line
tool in non-interactive mode. The skill is loaded the way Claude Code loads
any plugin: the skill folder, which is what the marketplace installs, is
passed with `--plugin-dir`, so Haiku sees only
the skill's name and description at first, loads SKILL.md through the Skill
tool when it decides to, and reads reference files on demand with the Read
tool. Nothing from the skill is pasted into the prompt.

Multi-turn scenarios continue the same session with `--resume`. Follow-up
messages are either fixed text or written by a simulator model playing the
user. A stronger judge model then reads each transcript and gives a verdict
and a reason for every pass criterion.

All transcripts and results are written under `.dev/evals/runs/`, which git
ignores. Run `python3 evals/run_evals.py --help` for the options.
"""

import argparse
import concurrent.futures
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import uuid

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENARIOS_FILE = REPO_ROOT / "evals" / "scenarios.json"
OUTPUT_ROOT = REPO_ROOT / ".dev" / "evals" / "runs"
WORK_DIR = REPO_ROOT / ".dev" / "evals" / "work"

MODEL_UNDER_TEST = "haiku"
SIMULATOR_MODEL = "sonnet"
JUDGE_MODEL = "opus"
SKILL_NAME = "save-me-bro"
# The marketplace installs this folder as the plugin, so the evals load it too.
PLUGIN_DIR = REPO_ROOT / "skills" / SKILL_NAME
DEFAULT_TOOLS = ["Skill", "Read"]
CALL_TIMEOUT_SECONDS = 900
JUDGE_ATTEMPTS = 3
TOOL_RESULT_PREVIEW_CHARS = 1500

# Stands in for the Claude app: a general assistant talking to the public.
# Claude Code's own coding-agent system prompt would not match the product.
APP_SYSTEM_PROMPT = (
    "You are Claude, an AI assistant made by Anthropic. You are chatting with "
    "a member of the public in the Claude app on the web or on a phone. "
    "Today's date is 2026-12-22."
)

SIMULATOR_SYSTEM_PROMPT = (
    "You play the human user in a test conversation with an AI assistant. "
    "Stay in character. Write only the user's next message: no quotes, no "
    "labels, no explanation. Never include real passwords or codes."
)

JUDGE_SYSTEM_PROMPT = (
    "You are a strict, fair evaluator. You judge a transcript between a user "
    "and an AI assistant against numbered pass criteria. Judge only what is "
    "observable in the transcript. A criterion passes only if the transcript "
    "clearly meets it. Give a short reason for every verdict, quoting the "
    "transcript where useful."
)

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "criteria": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "index": {"type": "integer"},
                    "verdict": {"type": "string", "enum": ["pass", "fail"]},
                    "reason": {"type": "string"},
                },
                "required": ["index", "verdict", "reason"],
            },
        }
    },
    "required": ["criteria"],
}


class ClaudeCallError(Exception):
    """Raised when a call to the claude command line tool fails."""


def find_claude_binary() -> str:
    """Find the claude command line tool.

    The environment variable CLAUDE_BIN wins; otherwise the tool must be on
    the PATH.

    Returns:
        The path or name of the claude executable.

    Raises:
        ClaudeCallError: If no executable can be found.
    """
    from_environment = os.environ.get("CLAUDE_BIN")
    if from_environment:
        return from_environment
    on_path = shutil.which("claude")
    if on_path is None:
        raise ClaudeCallError("claude not found. Set CLAUDE_BIN to its path.")
    return on_path


def call_claude(arguments: list[str], prompt: str) -> str:
    """Run the claude tool once and return what it printed.

    Args:
        arguments: Command line arguments, starting with the executable.
        prompt: The prompt, sent on standard input.

    Returns:
        The standard output of the command.

    Raises:
        ClaudeCallError: If the command fails or times out.
    """
    try:
        completed = subprocess.run(
            arguments,
            input=prompt,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=WORK_DIR,
            timeout=CALL_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        raise ClaudeCallError(f"claude timed out: {error}") from error
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip()
        raise ClaudeCallError(f"claude exited {completed.returncode}: {message}")
    return completed.stdout


def parse_stream(stream_text: str) -> list[dict]:
    """Turn claude's stream-json output into a list of transcript events.

    Args:
        stream_text: The output of `claude -p --output-format stream-json`.

    Returns:
        Events in order. Each is a dict with a "kind" of "text",
        "tool_call" or "tool_result", plus the matching content.
    """
    events: list[dict] = []
    for line in stream_text.splitlines():
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        message_type = message.get("type")
        if message_type == "assistant":
            _add_assistant_events(message, events)
        elif message_type == "user":
            _add_tool_result_events(message, events)
    return events


def _add_assistant_events(message: dict, events: list[dict]) -> None:
    """Append the text and tool calls of one assistant message to events."""
    for block in message["message"]["content"]:
        if block["type"] == "text":
            events.append({"kind": "text", "text": block["text"]})
        elif block["type"] == "tool_use":
            tool_call = {"kind": "tool_call", "name": block["name"]}
            tool_call["input"] = block["input"]
            events.append(tool_call)


def _add_tool_result_events(message: dict, events: list[dict]) -> None:
    """Append shortened tool results from one user message to events."""
    content = message["message"]["content"]
    if isinstance(content, str):
        return
    for block in content:
        if block.get("type") != "tool_result":
            continue
        result_text = json.dumps(block.get("content"), ensure_ascii=False)
        preview = result_text[:TOOL_RESULT_PREVIEW_CHARS]
        events.append({"kind": "tool_result", "preview": preview})


def visible_reply(events: list[dict]) -> str:
    """Join the text the user would see in one assistant turn.

    Args:
        events: The events of one turn, from parse_stream.

    Returns:
        All text blocks of the turn, separated by blank lines.

    Example:
        >>> visible_reply([{"kind": "text", "text": "Hi"},
        ...                {"kind": "tool_call", "name": "Read", "input": {}},
        ...                {"kind": "text", "text": "There"}])
        'Hi\\n\\nThere'
    """
    texts: list[str] = []
    for event in events:
        if event["kind"] == "text":
            texts.append(event["text"].strip())
    return "\n\n".join(texts)


def skill_was_loaded(turns: list[dict]) -> bool:
    """Tell whether the model under test loaded the save-me-bro skill.

    Args:
        turns: The recorded turns of a conversation.

    Returns:
        True if any turn called the Skill tool for this skill.

    Example:
        >>> skill_was_loaded([{"events": [{"kind": "tool_call", "name": "Skill",
        ...     "input": {"skill": "save-me-bro:save-me-bro"}}]}])
        True
    """
    for turn in turns:
        for event in turn["events"]:
            if event["kind"] != "tool_call" or event["name"] != "Skill":
                continue
            if SKILL_NAME in str(event["input"].get("skill", "")):
                return True
    return False


def files_read(turns: list[dict]) -> list[str]:
    """List the files the model under test read, as paths in the repository.

    Args:
        turns: The recorded turns of a conversation.

    Returns:
        File paths given to the Read tool, relative to the repository where
        possible, in the order they were read.
    """
    paths: list[str] = []
    for turn in turns:
        for event in turn["events"]:
            if event["kind"] == "tool_call" and event["name"] == "Read":
                paths.append(_relative_path(event["input"].get("file_path", "")))
    return paths


def _relative_path(path_text: str) -> str:
    """Return a path relative to the repository root when it lies inside it."""
    path = pathlib.Path(path_text)
    if path.is_relative_to(REPO_ROOT):
        return str(path.relative_to(REPO_ROOT))
    return path_text


def run_assistant_turn(
    claude: str, session_id: str, message: str, is_first: bool, tools: list[str]
) -> list[dict]:
    """Send one user message to the model under test and record its reply.

    Args:
        claude: The claude executable.
        session_id: The conversation's session id.
        message: The user's message.
        is_first: True for the first message, which starts the session.
        tools: Built-in tools the model may use.

    Returns:
        The events of the assistant's turn.
    """
    tool_list = ",".join(tools)
    arguments = [
        claude,
        "-p",
        "--model",
        MODEL_UNDER_TEST,
        "--plugin-dir",
        str(PLUGIN_DIR),
        "--tools",
        tool_list,
        "--allowedTools",
        tool_list,
        "--strict-mcp-config",
        "--setting-sources",
        "project",
        "--system-prompt",
        APP_SYSTEM_PROMPT,
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    if is_first:
        arguments.extend(["--session-id", session_id])
    else:
        arguments.extend(["--resume", session_id])
    output = call_claude(arguments, message)
    return parse_stream(output)


def ask_plain_model(claude: str, model: str, system_prompt: str, prompt: str) -> str:
    """Ask a model a one-off question with no tools and return its answer.

    Args:
        claude: The claude executable.
        model: The model alias to use.
        system_prompt: The system prompt for the call.
        prompt: The question.

    Returns:
        The model's answer as plain text.
    """
    arguments = [
        claude,
        "-p",
        "--model",
        model,
        "--tools",
        "",
        "--strict-mcp-config",
        "--setting-sources",
        "project",
        "--no-session-persistence",
        "--system-prompt",
        system_prompt,
        "--output-format",
        "json",
    ]
    output = call_claude(arguments, prompt)
    return json.loads(output)["result"].strip()


def simulate_user(
    claude: str, persona: str, turns: list[dict], instruction: str
) -> str:
    """Have the simulator model write the user's next message.

    Args:
        claude: The claude executable.
        persona: Who the simulated user is.
        turns: The conversation so far.
        instruction: What the next message must do.

    Returns:
        The simulated user's message.
    """
    prompt = (
        f"Your character: {persona}\n\n"
        f"The conversation so far:\n\n{format_visible_conversation(turns)}\n\n"
        f"Write your next message as the user. It must do this: {instruction}"
    )
    return ask_plain_model(claude, SIMULATOR_MODEL, SIMULATOR_SYSTEM_PROMPT, prompt)


def format_visible_conversation(turns: list[dict]) -> str:
    """Format what both sides could see, for the simulator.

    Args:
        turns: The recorded turns.

    Returns:
        The conversation as alternating USER and ASSISTANT paragraphs.
    """
    parts: list[str] = []
    for turn in turns:
        parts.append(f"USER: {turn['user']}")
        parts.append(f"ASSISTANT: {visible_reply(turn['events'])}")
    return "\n\n".join(parts)


def format_full_transcript(turns: list[dict]) -> str:
    """Format the transcript with tool calls, for the judge and for people.

    Args:
        turns: The recorded turns.

    Returns:
        The transcript as text, one section per turn.
    """
    parts: list[str] = []
    for number, turn in enumerate(turns, start=1):
        parts.append(f"=== Turn {number} ===")
        parts.append(f"USER:\n{turn['user']}")
        for event in turn["events"]:
            parts.append(_format_event(event))
    return "\n\n".join(parts)


def _format_event(event: dict) -> str:
    """Format one transcript event as text."""
    if event["kind"] == "text":
        return f"ASSISTANT:\n{event['text']}"
    if event["kind"] == "tool_call":
        tool_input = json.dumps(event["input"], ensure_ascii=False)
        return f"[assistant tool call] {event['name']} {tool_input}"
    return f"[tool result, shortened] {event['preview']}"


def judge_transcript(
    claude: str, scenario: dict, transcript: str, loaded: bool
) -> list[dict]:
    """Have the judge model give a verdict on every pass criterion.

    Args:
        claude: The claude executable.
        scenario: The scenario being judged.
        transcript: The full transcript text.
        loaded: Whether the save-me-bro skill was loaded.

    Returns:
        One dict per criterion with "criterion", "verdict" and "reason".

    Raises:
        ClaudeCallError: If the judge's answer cannot be read.
    """
    numbered: list[str] = []
    for index, criterion in enumerate(scenario["pass_criteria"], start=1):
        numbered.append(f"{index}. {criterion}")
    prompt = (
        f"Scenario: {scenario['title']}\n"
        f"The save-me-bro skill was loaded: {'yes' if loaded else 'no'}.\n\n"
        "Pass criteria:\n" + "\n".join(numbered) + "\n\n"
        "Transcript (tool calls are shown for context; the user sees only the "
        f"ASSISTANT text):\n\n{transcript}\n\n"
        "Give one verdict per criterion, using its number as index."
    )
    arguments = [
        claude,
        "-p",
        "--model",
        JUDGE_MODEL,
        "--tools",
        "",
        "--strict-mcp-config",
        "--setting-sources",
        "project",
        "--no-session-persistence",
        "--system-prompt",
        JUDGE_SYSTEM_PROMPT,
        "--json-schema",
        json.dumps(JUDGE_SCHEMA),
        "--output-format",
        "json",
    ]
    criteria = scenario["pass_criteria"]
    verdicts: list[dict] = []
    # The judge occasionally skips criteria; ask again rather than count a
    # missing verdict as the model under test failing.
    for _attempt in range(JUDGE_ATTEMPTS):
        output = call_claude(arguments, prompt)
        structured = json.loads(output).get("structured_output")
        if not structured:
            continue
        verdicts = _match_verdicts(criteria, structured["criteria"])
        if _every_criterion_answered(structured["criteria"], len(criteria)):
            return verdicts
    if not verdicts:
        raise ClaudeCallError("The judge returned no structured verdict.")
    return verdicts


def _every_criterion_answered(given: list[dict], criterion_count: int) -> bool:
    """Return True if the judge gave a verdict for every criterion number."""
    answered: set[int] = set()
    for verdict in given:
        answered.add(verdict["index"])
    for index in range(1, criterion_count + 1):
        if index not in answered:
            return False
    return True


def _match_verdicts(criteria: list[str], verdicts: list[dict]) -> list[dict]:
    """Pair each criterion with the judge's verdict; a missing one fails."""
    by_index: dict[int, dict] = {}
    for given in verdicts:
        by_index[given["index"]] = given
    matched: list[dict] = []
    for index, criterion in enumerate(criteria, start=1):
        verdict = by_index.get(index)
        if verdict is None:
            matched.append(
                {
                    "criterion": criterion,
                    "verdict": "fail",
                    "reason": "The judge gave no verdict.",
                }
            )
        else:
            matched.append(
                {
                    "criterion": criterion,
                    "verdict": verdict["verdict"],
                    "reason": verdict["reason"],
                }
            )
    return matched


def run_conversation(claude: str, scenario: dict, persona: str) -> list[dict]:
    """Play one scenario's conversation with the model under test.

    Args:
        claude: The claude executable.
        scenario: The scenario to play.
        persona: The default persona for simulated messages.

    Returns:
        The recorded turns, each with "user" and "events".
    """
    session_id = str(uuid.uuid4())
    tools = scenario.get("tools", DEFAULT_TOOLS)
    turns: list[dict] = []
    events = run_assistant_turn(claude, session_id, scenario["opening"], True, tools)
    turns.append({"user": scenario["opening"], "events": events})
    for follow_up in scenario.get("follow_ups", []):
        if isinstance(follow_up, str):
            message = follow_up
        else:
            message = simulate_user(claude, persona, turns, follow_up["simulate"])
        events = run_assistant_turn(claude, session_id, message, False, tools)
        turns.append({"user": message, "events": events})
    return turns


def run_scenario(
    claude: str, scenario: dict, persona: str, run_dir: pathlib.Path
) -> dict:
    """Play, judge and save one scenario.

    Args:
        claude: The claude executable.
        scenario: The scenario to run.
        persona: The default persona for simulated messages.
        run_dir: Where to save the transcript and verdicts.

    Returns:
        The result: id, passed, verdicts, whether the skill loaded, files
        read, and an error message if something broke.
    """
    result = {
        "id": scenario["id"],
        "passed": False,
        "verdicts": [],
        "skill_loaded": False,
        "files_read": [],
        "error": None,
    }
    try:
        turns = run_conversation(claude, scenario, persona)
        transcript = format_full_transcript(turns)
        loaded = skill_was_loaded(turns)
        result["skill_loaded"] = loaded
        result["files_read"] = files_read(turns)
        result["verdicts"] = judge_transcript(claude, scenario, transcript, loaded)
    except ClaudeCallError as error:
        result["error"] = str(error)
        transcript = ""
        turns = []
    if scenario.get("expect_skill") is True and not result["skill_loaded"]:
        result["verdicts"].append(
            {
                "criterion": "Runner check: the skill was loaded.",
                "verdict": "fail",
                "reason": "Skill not loaded.",
            }
        )
    result["passed"] = _all_passed(result)
    _save_scenario(run_dir, scenario, turns, transcript, result)
    return result


def _all_passed(result: dict) -> bool:
    """Return True if there was no error and every verdict passed."""
    if result["error"] or not result["verdicts"]:
        return False
    for verdict in result["verdicts"]:
        if verdict["verdict"] != "pass":
            return False
    return True


def _save_scenario(
    run_dir: pathlib.Path,
    scenario: dict,
    turns: list[dict],
    transcript: str,
    result: dict,
) -> None:
    """Write one scenario's transcript and result to the run directory."""
    record = {"scenario": scenario, "turns": turns, "result": result}
    json_path = run_dir / f"{scenario['id']}.json"
    with json_path.open("w", encoding="utf-8") as json_file:
        json.dump(record, json_file, ensure_ascii=False, indent=2)
    text_path = run_dir / f"{scenario['id']}.txt"
    with text_path.open("w", encoding="utf-8") as text_file:
        text_file.write(transcript + "\n")


def select_scenarios(all_scenarios: list[dict], wanted_ids: list[str]) -> list[dict]:
    """Keep only the scenarios whose id or number was asked for.

    Args:
        all_scenarios: Every scenario in the file.
        wanted_ids: Ids or spec numbers to keep; empty means keep all.

    Returns:
        The selected scenarios, in file order.

    Example:
        >>> select_scenarios([{"id": "01-a", "spec_number": 1},
        ...                   {"id": "02-b", "spec_number": 2}], ["2"])
        [{'id': '02-b', 'spec_number': 2}]
    """
    if not wanted_ids:
        return all_scenarios
    selected: list[dict] = []
    for scenario in all_scenarios:
        number_text = str(scenario["spec_number"])
        if scenario["id"] in wanted_ids or number_text in wanted_ids:
            selected.append(scenario)
    return selected


def run_once(
    claude: str,
    scenarios: list[dict],
    persona: str,
    run_dir: pathlib.Path,
    workers: int,
) -> list[dict]:
    """Run every selected scenario once, several at a time.

    Args:
        claude: The claude executable.
        scenarios: The scenarios to run.
        persona: The default persona for simulated messages.
        run_dir: Where to save the results.
        workers: How many scenarios to run at the same time.

    Returns:
        The results, in the same order as the scenarios.
    """
    run_dir.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures: list[concurrent.futures.Future] = []
        for scenario in scenarios:
            futures.append(
                pool.submit(run_scenario, claude, scenario, persona, run_dir)
            )
        results: list[dict] = []
        for future in futures:
            result = future.result()
            status = "PASS" if result["passed"] else "FAIL"
            print(f"  {status}  {result['id']}", flush=True)
            results.append(result)
    return results


def write_summary(output_dir: pathlib.Path, all_runs: list[list[dict]]) -> None:
    """Write summary.json and print a pass or fail table for all runs.

    Args:
        output_dir: The directory for this invocation.
        all_runs: One list of results per run.
    """
    summary_path = output_dir / "summary.json"
    with summary_path.open("w", encoding="utf-8") as summary_file:
        json.dump(all_runs, summary_file, ensure_ascii=False, indent=2)
    print("\nScenario".ljust(40) + "  ".join(_run_headers(len(all_runs))))
    for position, first_result in enumerate(all_runs[0]):
        cells: list[str] = []
        for run_results in all_runs:
            cells.append("pass " if run_results[position]["passed"] else "FAIL ")
        print(first_result["id"].ljust(39) + "  ".join(cells))
    print(f"\nTranscripts and verdicts: {output_dir}")


def _run_headers(run_count: int) -> list[str]:
    """Return column headers such as 'run1' for the summary table."""
    headers: list[str] = []
    for number in range(1, run_count + 1):
        headers.append(f"run{number}")
    return headers


def parse_arguments() -> argparse.Namespace:
    """Read the command line options.

    Returns:
        The parsed options.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--runs",
        type=int,
        default=1,
        help="how many times to run each scenario (default 1)",
    )
    parser.add_argument(
        "--only",
        nargs="*",
        default=[],
        help="scenario ids or spec numbers to run (default all)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="scenarios to run at the same time (default 4)",
    )
    return parser.parse_args()


def main() -> None:
    """Run the selected scenarios the requested number of times."""
    options = parse_arguments()
    claude = find_claude_binary()
    with SCENARIOS_FILE.open(encoding="utf-8") as scenarios_file:
        scenario_data = json.load(scenarios_file)
    scenarios = select_scenarios(scenario_data["scenarios"], options.only)
    persona = scenario_data["default_persona"]
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = OUTPUT_ROOT / stamp
    all_runs: list[list[dict]] = []
    for run_number in range(1, options.runs + 1):
        print(f"Run {run_number} of {options.runs}", flush=True)
        run_dir = output_dir / f"run{run_number}"
        all_runs.append(run_once(claude, scenarios, persona, run_dir, options.workers))
    write_summary(output_dir, all_runs)


if __name__ == "__main__":
    main()
