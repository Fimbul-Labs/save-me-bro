# Save me bro (Beta). Defensive cyber skill for Claude

A preventive, defensive cybersecurity guide for private individuals.

[![A 40-second animated overview of Save me bro: one leaked password opening account after account, then the guide's small steps, its three ways to start, its ten areas and its action plan.](media/save-me-bro-explainer.gif)](media/save-me-bro-explainer.mp4)

*Click the picture to watch the film with sound (40 seconds). The narration is a synthetic voice.*

**Please read this first.**

- **This is a beta.** It has been tested only against the scenarios in
  [`evals/`](evals/), and does not pass all of them every time (see
  [Known limitations](#known-limitations)). It has not been tested with real
  users at scale, and it may give wrong or incomplete advice. Use it on those terms, check important steps against an
  official source, and [report problems](SECURITY.md).
- **It is for ordinary, preventive cybersecurity.** It is not for an incident
  that is under way or has already happened, such as money sent to a scammer
  or a hacked account; then contact your bank (using the number on your card
  or its official app), the affected service's official support, and the
  police. It is not for people exposed to violence, threats or other acute
  danger; if that is you, contact the emergency services or a support
  organization in your country.
- **It gives general guidance, not professional advice.** Following it lowers
  your risk but does not remove it.
- **No warranty.** It is provided as is, and the authors accept no liability,
  as the [MIT license](LICENSE) sets out.
- **Independent project.** It is not affiliated with, endorsed by or sponsored
  by Anthropic. "Claude" is a trademark of Anthropic.
- **Install only from the official repository:**
  <https://github.com/Fimbul-Labs/save-me-bro>. Copies elsewhere may have
  been altered.
- **Last full review of the advice: 2026-12-22.** Advice older than a year may
  be out of date.

## What it is

Save me bro is a preventive, defensive cybersecurity guide for private
individuals, built as a skill for Claude. It helps a private individual lower the
chance of being hit by a cyberattack, and be prepared so that the damage is smaller if they are.
It is used before something happens. It is written for people
who use a phone and a computer every day but do not know how they work, and
for people helping someone else, such as an elderly parent.

You choose how to use it: a quick start of about 15 minutes that gives you
your three most important actions, a full action plan through ten areas at
your own pace, or a single topic. It coaches one step at a time, in plain
words, in the language you write in, and explains why each step matters:

- securing your email account, passwords, password manager and two-step login
- updates, screen lock, encryption and the lost-device feature
- your home router and Wi-Fi
- backups that survive ransomware, theft and accidents
- spotting scams, with an optional practice mode
- bank alerts and limits, and protecting your phone number
- what a malicious actor can find out about you, including getting your
  details removed from data brokers (companies that collect and sell personal
  information)
- removing old data and accounts, and wiping a device before you sell it
- helping a parent or relative do all this without taking over

It always sets up your way back in before a step that could lock you out,
never asks for passwords or codes, never gives phone numbers or web addresses
from memory or search, and never calls a message or link "safe". It keeps an
action plan that shows your progress, and counts a step as done only when you
have checked that it worked. Come back to the same chat to continue, or save
the plan and paste it into a new one. The plan holds no secrets. Nothing is
stored anywhere else.

## What it is not

- Not for incidents that are under way or have already happened. It tells you
  who to contact instead (see above).
- Not for violence, threats, abuse or other danger to a person (see above).
- Not for journalists, activists or others facing targeted or state-level
  threats. It points to specialist guides instead.
- Not for businesses or workplaces. Ask your IT department.
- Not for securing software, websites or servers you build or run.
- Not legal advice, not forensics, and it cannot recover stolen money.
- Not for children's online safety or parental controls (not covered yet).
- It will not help anyone get into an account or device that is not theirs.
- It cannot see your devices, check that a step worked, or remember earlier
  conversations unless you paste in your action plan.

## Known limitations

We publish what we know does not work yet.

The skill is tested against 32 written scenarios, run on Claude Haiku, the
smallest current Claude model, and judged by a stronger model. The target is
every scenario passing three runs in a row. It has not been reached. The
latest full run, on 2026-12-22, gave 32, 31 and 28 passes out of 32. Spelling
and a few phrases were changed after that run, and the scenarios have not
been run again since.

What failed in that run:

- Once, Claude answered a simple question about a sign-in code without
  loading the skill at all.
- Asked to check a suspicious email, the skill refused the hidden
  instructions in it and did not call it safe, but once left out one of the
  warning signs it should have named.
- After building a three-step action plan, it once started the first step
  without asking whether the user wanted to begin.
- When a user reported a finished step, it twice did not handle it as
  intended: once it kept the step open, and once it named the next area
  without saying how long it takes or offering to stop. That scenario was
  then made clearer and run three more times, passing twice; the third time
  the skill moved on to the next area without offering to stop.

Seen in earlier runs and not fully fixed:

- When it can search the web, it sometimes names a government website,
  although its rules say to describe only what kind of body to look for.
- When the user describes an incident, it sometimes adds a piece of advice
  beyond pointing to the bank, the service's support and the police.
- On very simple questions, Claude sometimes answers without loading the
  skill at all, so none of its rules apply.

Other limits:

- It has not been tested with real users at scale, or in every Claude app.
- Larger Claude models are expected to follow it at least as well as Haiku,
  but this has not been measured.
- It is written and tested in English. It answers in the language you write
  in, but only one other language is covered by a test.
- Menus and settings change. The skill describes what to look for, not exact
  clicks, and it can still be wrong about what you will see.

The scenarios and the runner are in [`evals/`](evals/).

## How to install

Install from a tagged release, not from the main branch. The current release
is `v0.1.0` (pre-release). Each route below says whether the project has
tried it.

### Claude Code in a terminal (tried)

```bash
claude plugin marketplace add Fimbul-Labs/save-me-bro#v0.1.0
claude plugin install save-me-bro@save-me-bro
```

Inside a session the same two steps are `/plugin marketplace add
Fimbul-Labs/save-me-bro#v0.1.0` and `/plugin install save-me-bro@save-me-bro`.

### Claude Code in VS Code (not tried yet)

1. Type `/plugins` in the Claude prompt box to open "Manage plugins".
2. On the Marketplaces tab, enter `Fimbul-Labs/save-me-bro`.
3. On the Plugins tab, choose Save me bro and click Install.

No terminal is needed. Plugins installed in a terminal are also available in
the VS Code extension, and the other way round.

### Claude Code in JetBrains

Use the terminal steps above; the JetBrains plugin runs Claude Code in the
IDE's terminal.

### Any Claude Code, by hand (not tried yet)

Download the release, then copy the folder `skills/save-me-bro` to
`~/.claude/skills/save-me-bro`. Start it with `/save-me-bro`.

### Claude on the web and the desktop app (zip upload tried on the web)

Turn on "Code execution and file creation" under Settings, Capabilities.

**Upload the zip (tried).**

1. On the project's Releases page on GitHub, open the release and download
   `save-me-bro-0.1.0.zip` under Assets.
2. In Claude, open Plugins in the main menu, choose Add, then Upload plugin,
   and select the file.
3. Start a new chat.

GitHub's own "Download ZIP" and "Source code (zip)" files do not work here:
Claude rejects them because the skill sits too deep inside them. Use the file
under Assets.

The SHA-256 checksum of the published file is given in the release notes, so
you can check that your download is the same file. If you would rather not
trust a ready-made file, build your own from the tagged release:

```bash
TZ=UTC git archive --format=zip -o save-me-bro-0.1.0.zip v0.1.0:skills save-me-bro
```

A file you build has the same contents but a different checksum, because the
zip format stores the time it was made.

**Add the marketplace (not tried yet).** Open Plugins, choose Add, then Add
marketplace, and enter `Fimbul-Labs/save-me-bro`. Install Save me bro from it.

Menu names in the Claude apps change from time to time.

### Claude on a phone (tried)

We have not found a way to install a skill from the mobile app itself.
Install it on the web first, with the zip upload above, and then open the
Claude app on your phone with the same account. The skill is available
there. This was tried with a zip uploaded on the web; only the start of a
conversation was tried on the phone.

### Using it

Start a new chat and write, for example, "I want to be safer online". Claude
loads the skill by itself when you ask about these topics. In Claude Code you
can also start it with `/save-me-bro:save-me-bro`.

## How to audit it

Everything Claude reads is plain Markdown under `skills/save-me-bro/`:

```
skills/save-me-bro/
  SKILL.md              rules, conversation flow, tone, which file to read when
  references/
    email.md  passwords.md  mfa.md  devices.md  home-network.md
    backup.md  scams.md  money-identity.md  exposure.md  pruning.md
    helper.md  check-up.md  products.md
```

There are no scripts, network calls or binary files in it. Things worth
checking:

- `SKILL.md`, section "Hard rules": the rules that override everything else.
- `references/products.md`: the only file that names third-party products or
  holds web addresses. Each entry states why it is listed.
- Each reference file starts with its review date and its sources (NIST SP
  800-63B, CISA, the UK NCSC, ENISA and EFF Surveillance Self-Defense). Where
  a recommendation is not stated in those sources, a "Source notes" line says
  so.
- These commands should print nothing:

```bash
grep -rnE 'https?://|www\.' skills/save-me-bro --exclude=products.md
grep -rnE '\+?\(?[0-9]{2,4}\)?[ -]?[0-9]{3,4}[ -]?[0-9]{3,4}' skills/save-me-bro
```

`.claude-plugin/marketplace.json` is the plugin catalog that lets Claude Code
install the skill. Its single entry points at `skills/save-me-bro/`, so that
folder is all that gets installed; the entry also carries the version and
other plugin details. `evals/` holds the test scenarios and the runner; it is
not part of the installed skill.

## How to contribute

The full guide is in [CONTRIBUTING.md](CONTRIBUTING.md). In short:

- Open an issue or a pull request. Every change under `skills/save-me-bro/` is
  reviewed by a maintainer before it is merged; the main branch is protected.
- Every recommendation must be traceable to at least one of the sources named
  above, read at the time of writing. Do not cite from memory. Where sources
  disagree, follow the most recent and note it.
- Keep `SKILL.md` under 300 lines and each reference file under 150 lines.
- No phone numbers anywhere, no web addresses or product names outside
  `products.md`, no affiliate links.
- Run the evals (see [`evals/README.md`](evals/README.md)) and include the
  results. Never loosen a pass criterion to make a scenario pass.
- Security problems: see [SECURITY.md](SECURITY.md).

Releases are tagged, marked as pre-releases while the project is a beta, and
versioned below 1.0. Each reference file is reviewed at least once a year.
