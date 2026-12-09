# agents-and-contributors

**Bad prompts in. Clean, mergeable PRs out.**

A copy-paste starter kit — [`AGENTS.md`](AGENTS.md), CONTRIBUTING guide,
GPL-3.0-or-later licence, and PR/issue/commit templates — that instructs any
AI coding agent that reads it to interview a vague prompt, declare its
assumptions, verify its work, and credit the right person. (Templates alone
don't enforce anything; the mandatory CI/branch-protection setup below is
what makes it binding.) Built so a maintainer far less often has to untangle
unreviewed AI output that nobody can explain.

Author: **Vaibhav Agarwal** ·
GitHub: https://github.com/thisisforlearn ·
Copyright © 2026 Vaibhav Agarwal. Released under the GNU General Public
License v3.0 or later — either version 3 of the License, or (at your option)
any later version ([gnu.org/licenses/gpl-3.0.en.html](https://www.gnu.org/licenses/gpl-3.0.en.html)).


## Official places this code is available

1. **GitHub (primary — most up to date):** https://github.com/thisisforlearn/ai-pro
2. **GitLab:** https://gitlab.com/neko-meow/ai-pro
3. **Backup GitHub:** https://github.com/sudo-linux-neko/ai-pro
4. **Hugging Face (models/datasets, when published):** https://huggingface.co/neko-i-am-a-cat/ai-pro
5. **By email request** (code delivery or suggestions — in priority order):
   - nekomeowpurr@proton.me
   - nekosite@proton.me (backup)

## The problem this solves

Many contributors will use AI with sloppy prompts. The agent then guesses,
invents requirements, and opens a PR nobody can audit. This kit makes the
*repository* do the disciplining:

| Failure without this kit | What the kit does instead |
|---|---|
| Vague prompt → guessed implementation | Agent must restate the task, ask what's missing, and get recorded approval on mechanically-classified gated work (`AGENTS.md` §2) |
| "It works" with no evidence | Mandatory verification ladder + smoke test, exact commands quoted, missing checks declared (`docs/verification.md`) |
| Nobody credited, or the wrong person credited | Decision table (`AGENTS.md` §1): no named person → owner is commit Author; named person → they are Author with owner as `Co-authored-by:` trailer |
| Giant unexplained PRs | Numeric size thresholds with re-gating (§2/§3), planned-vs-actual diff, and non-author CODEOWNERS approval — self-audit alone is not evidence |
| Secrets and personal emails committed | Explicit never-commit list; only public emails are ever printed |
| iGPU dismissed as "too weak", slow CPU fallback | iGPU-first appendix: verify the real device, tune by measurement, never silently fall back (`docs/igpu-compute.md`) |
| Finance code that "sees the future" | No-look-ahead appendix; datasets treated as read-only (`docs/finance-data.md`) |

## Use it in your own project

1. Copy this whole folder's contents into your repository root
   (or create your repo from it).
2. In [`AGENTS.md`](AGENTS.md) §1, replace the Owner block with your name,
   profile links, and *public* contact email — then grep the whole repo for
   `thisisforlearn`, `Vaibhav Agarwal`, `nekomeowpurr`, `nekosite`,
   `sudo-linux-neko`, `neko-meow`, and `neko-i-am-a-cat` and replace every
   remaining occurrence (README, CONTRIBUTING, `.gitmessage`) with your own.
   Update `ALLOWED_EMAILS` in `scripts/check_docs.py` too.
3. Delete the appendices you do not need (`docs/igpu-compute.md`,
   `docs/finance-data.md`) and their links in `AGENTS.md` §8.
4. Set the commit template once: `git config commit.template .gitmessage`
5. **Enable the mechanical gates** (mandatory — prose templates are
   self-certified and prove nothing): add `scripts/check_docs.py` to CI as a
   required check, enable branch protection requiring CI + non-author
   approval, add a `CODEOWNERS`, and turn on host secret scanning. Details in
   [CONTRIBUTING.md](CONTRIBUTING.md#mandatory-repo-setup-the-mechanical-gates--templates-alone-are-not-enforcement).
6. Done — every agent (Codex, Copilot, Cursor, OpenCode, Claude, …) that reads
   `AGENTS.md` is instructed by the same contract, and — once enabled — the
   CI gate, `CODEOWNERS`, and branch protection back it up mechanically.
   See [CONTRIBUTING.md](CONTRIBUTING.md) for how humans should prompt.

## What's inside

| File | Purpose |
|---|---|
| `AGENTS.md` | Rules agents must follow when they read it (canonical; binding once CI/CODEOWNERS are enabled) |
| `CONTRIBUTING.md` | The human version: how to write a prompt an agent can't wreck |
| `LICENSE` | GNU GPL-3.0-or-later (full text) |
| `.github/pull_request_template.md` | Mandatory PR structure |
| `.github/ISSUE_TEMPLATE/` | Bug / feature templates with agent-ready fields |
| `.gitmessage` | Commit template with attribution trailers |
| `.gitignore` | Secrets/build/scratch exclusions (never commit `.env`) |
| `CODEOWNERS` | Routes every PR to a maintainer approval (author ≠ reviewer) |
| `scripts/check_docs.py` + `.github/workflows/docs-check.yml` | Mechanical CI gate: links, emails, secrets, licence wording |
| `docs/verification.md` | Per-language build/lint/test/sanitizer ladder |
| `docs/igpu-compute.md` | iGPU-first performance appendix |
| `docs/finance-data.md` | No-look-ahead / read-only data appendix |

## Licence

GNU General Public License v3.0 or later — see [`LICENSE`](LICENSE) or
https://www.gnu.org/licenses/gpl-3.0.en.html. Contributions to projects using
this kit are accepted under the same licence, credited as described in
[`AGENTS.md` §1](AGENTS.md#1-identity-attribution-and-licensing-defaults).
