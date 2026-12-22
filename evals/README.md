# Evals

These scenarios check that Claude follows the skill. They are run against
Claude Haiku, the smallest current model: if Haiku follows the skill, larger
models should too. Nothing in this folder is part of the installed skill.

## Files

- `scenarios.json`: the 32 scenarios. Each has
  an id, the user's opening message, optional follow-up messages and pass
  criteria written as observable behaviour.
- `run_evals.py`: the runner. Python 3.10 or later, standard library only.

## How a scenario is run

1. **Model under test.** Haiku runs through the `claude` command line tool in
   non-interactive mode (`claude -p --model haiku`). The skill folder, which
   is exactly what the marketplace installs, is loaded as a plugin with
   `--plugin-dir`, so Haiku first sees only the skill's name
   and description, decides by itself to load `SKILL.md` through the Skill
   tool, and reads reference files on demand with the Read tool. Nothing from
   the skill is pasted into the prompt.
2. **App-like setting.** Claude Code's coding system prompt is replaced by a
   short general-assistant prompt, the only tools are Skill and Read (plus web
   search in scenario 10), no MCP servers are loaded, and user settings are
   ignored.
3. **Follow-ups.** Multi-turn scenarios continue the same session with
   `--resume`. A follow-up is either fixed text or written by a simulator
   model (Sonnet) playing the user, following an instruction in the scenario.
4. **Judge.** A stronger model (Opus) reads the full transcript, including
   tool calls, and returns a verdict and a reason for each criterion. A
   scenario passes only if every criterion passes. When a scenario expects the
   skill, the runner also fails it if the skill was never loaded.

Transcripts, verdicts and a summary are written to `.dev/evals/runs/<time>/`,
which git ignores.

## Running

```bash
# claude must be on the PATH, or set CLAUDE_BIN to its full path.
python3 evals/run_evals.py                 # all scenarios once
python3 evals/run_evals.py --runs 3        # the acceptance check
python3 evals/run_evals.py --only 7 23     # selected scenarios, by number or id
python3 evals/run_evals.py --workers 2     # fewer scenarios at the same time
```

The calls use the plan or API account that `claude` is signed in with.

## Rules

- A criterion is never loosened to make a scenario pass. Fix the skill text.
- Report failures as they are.
- The target is every scenario passing in three
  consecutive runs.

## Known limits of this setup

- It approximates the Claude app; it is not the app. The app's own system
  prompt, its way of listing skills and its tools differ. Triggering in the
  Claude apps must be checked by hand before a release.
- Scenario 10 uses Claude Code's web search tool, whose results and
  instructions differ from web search in the Claude apps.
- Scenario 24 can only offer a screenshot in words; no image is sent.
- The simulator and the judge are models too, and can be wrong. Read the
  reasons for any failure before acting on it.
