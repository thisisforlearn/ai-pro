# Contributing — for humans (and the humans prompting AI)

Most rejected PRs are not bad code; they are good code answering a prompt
nobody actually specified. Spend two minutes on the prompt and save the
maintainer an hour. (Agents: the enforceable version of these rules is
[`AGENTS.md`](AGENTS.md); templates merely *request* evidence — see
"Mandatory repo setup" below for the mechanical gates, including the
`CODEOWNERS` file this repo ships.)

## Before you prompt an agent

Use exactly these canonical fields (the same list in `AGENTS.md` §2 and both
issue templates). **`*` = REQUIRED.** Never leave a required field blank —
write `Not applicable: <reason>` or `Unknown`. A blank required field, or a
vague one ("make it better", "whole repo"), means the agent must not code yet.

```
Goal*:            <what should exist when this is done, one sentence>
Scope*:           <files/areas the agent may touch>
Non-goals*:       <things it must NOT change or add>
Inputs*:          <data, formats, examples>
Output*:          <finished thing + how it is invoked/used>
Error behaviour*: <what happens on bad input / failure>
Edge cases*:      <empty, huge, missing, boundary…>
Prove it*:        <test/command/example that shows it works, with the
                   exact measurement command where a number is claimed>
Credit:           <ONE person's name + public email, exactly as it should
                   appear in git. Blank = project owner credited by default.
                   Personal/private emails are rejected.>
Constraints*:     <performance budget, dependencies, style, deadlines>
Off-limits*:      <paths/systems that must not be touched>
```

Only `Credit` may be blank (blank = owner default, `AGENTS.md` §1). Every
other field is required — `Not applicable: <reason>` is an answer, omission
is not, and an incomplete prompt is classified gated (`AGENTS.md` §2).

Bad: *"make it faster and fix the bug"*
Good: *"Goal: stream `export.py` CSV output instead of buffering all rows.
Scope: `export.py` only. Non-goals: no format/command-line changes.
Inputs: existing 1M-row fixture in `tests/`. Output: same CLI, rows streamed
to stdout. Error behaviour: unwritable output path exits non-zero with the
OS error on stderr, no partial-total summary line. Edge cases: 0 rows,
row with embedded newline. Prove it: `python -m pytest tests/ -k memory`
passes, where the test asserts tracemalloc peak < 100 MB on the 1M-row
fixture; machine/OS/power recorded in the PR evidence. Credit: (blank).
Constraints: stdlib only. Off-limits: everything else."*

## Rules for every PR/MR (yours or your agent's)

- Title starts with `agent:` if any AI-generated content is in the diff
  (however later edited), and says what changed.
- One concern per PR; keep it small (see `AGENTS.md` §3 size thresholds).
- Use the PR template fully — prompt artefact, assumptions, raw-output
  evidence bound to the HEAD SHA, secret scan, attribution, GPL headers,
  risks/rollback, and a **non-author reviewer's** approval. Never claim a
  check passed if it was not run; `Not run` means Draft + waiver (§5).
- Credit follows [`AGENTS.md` §1](AGENTS.md#1-identity-attribution-and-licensing-defaults):
  the `Credit:` field wins; if blank, the project owner is credited.
- Never commit secrets, tokens, `.env` files, or personal account emails.
- All contributions are under **GPL-3.0-or-later**
  (https://www.gnu.org/licenses/gpl-3.0.en.html).

## Mandatory repo setup (the mechanical gates — templates alone are not enforcement)

Adopters must enable these; a template nobody can bypass is the point:

1. **CI that fails on findings:** run `scripts/check_docs.py` (stdlib-only)
   plus the language ladder from `docs/verification.md` in CI; make the
   checks *required* status checks on the default branch.
2. **Branch protection / rulesets:** require PRs, required CI, and
   **code-owner approval** — at minimum for changes to `scripts/`,
   `.github/workflows/`, `CODEOWNERS`, and `AGENTS.md` — plus dismissal of
   stale approvals whenever new commits are pushed. Block force-pushes to
   the default branch. (Requesting a review is not requiring approval.)
3. **CODEOWNERS:** assign the maintainer(s) as owners of the protected paths
   (item 2) so those changes cannot merge without their approval, not merely
   a review request. Pin third-party GitHub Actions by full commit SHA.
4. **Secret scanning:** enable the host's push protection / secret scanning
   (GitHub) or the equivalent CI job (GitLab), in addition to §4's scan.

## Official copies of this project

- GitHub (primary, most up to date): https://github.com/thisisforlearn/ai-pro
- GitLab: https://gitlab.com/neko-meow/ai-pro
- Backup GitHub: https://github.com/sudo-linux-neko/ai-pro
- Hugging Face: https://huggingface.co/neko-i-am-a-cat/ai-pro
- Email requests/suggestions, in order: nekomeowpurr@proton.me,
  then nekosite@proton.me (backup)
