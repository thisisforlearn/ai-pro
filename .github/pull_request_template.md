<!-- Keep every visible section. HTML comments may be removed once completed.
     Title: "agent: <specific change>" if any AI-generated content is in the
     diff; purely human PRs omit the prefix and state "AI used: no" below. -->

## Summary
<!-- What changed and why, readable in 30 seconds. -->

## Prompt & approval artefact
<!-- Verbatim original prompt, or link to the issue. -->
Original prompt/issue: 

<!-- Numbered clarifying questions with VERBATIM answers. If ungated,
     state the mechanical classification: <=3 files, <=200 lines, no trigger. -->
Questions & answers:
1. Q: 
   A: 

<!-- Gated work only: link the prompt-writer's host-account comment on the
     issue/PR approving the restatement+plan (create the issue first if none
     exists). A transcribed chat quote is NOT approval. -->
Approval (host comment link): 

Confirmed spec (goal / scope / non-goals / acceptance tests): 

| Assumption | Source | Alternative considered | Risk if wrong |
|---|---|---|---|
|  |  |  |  |

## Plan vs actual
Files inspected: 
Planned files/steps (link the host-timestamped pre-coding comment on the issue, or on a Draft PR opened before coding — commit-body plans are not evidence): 
Deviations from plan: 

Base = merge-base of the default branch and HEAD. Compute it with
`git merge-base origin/main HEAD`, then paste the real output of
`git diff --stat $(git merge-base origin/main HEAD) HEAD` below:

```
<paste real diff --stat output>
```

## Evidence
<!-- One block per check: exact command, exit code, timestamp, the HEAD SHA
     THAT CHECK ran against, OS/tool versions, fenced RAW output (replace
     every <raw output> placeholder — leftovers are a fail).
     Any commit after these runs invalidates affected checks: rerun. -->
Environment (OS, tool versions, power state if relevant): 
CI run link (language ladder): 

- [ ] Build — command: `` exit:  timestamp:  HEAD SHA: 

```
<raw output>
```

- [ ] Tests — command: `` exit:  timestamp:  HEAD SHA: 

```
<raw output; new-behaviour tests must show FAIL before / PASS after>
```

- [ ] Lint/format — command: `` exit:  timestamp:  HEAD SHA: 

```
<raw output>
```

- [ ] Smoke test — named trivial input + edge cases (input, expected exit/
      stderr, timeout vs actual): 

```
<raw output>
```

- [ ] Secret scan (diff vs merge-base + authors/trailers) — command:
      `python scripts/check_docs.py` + host secret scanning, exit: 

```
<raw output; any hit blocks merge>
```

- [ ] Git author headers verified for EVERY commit —
      `git log --format='%an <%ae>' $(git merge-base origin/main HEAD)..HEAD`: 

```
<paste output; every line must match the AGENTS.md §1 case>
```

- [ ] Stub/placeholder grep over the diff — command:
      `git diff $(git merge-base origin/main HEAD)...HEAD | grep -nE 'TODO|FIXME|XXX|HACK|NotImplementedError|return None'`: 

```
<paste output; only prohibition lines may match>
```

<!-- Anything not run: write "Not run: <reason>", set the PR Draft, link a
     follow-up issue, and get a maintainer waiver quoted below. -->

Waiver (only if a check was not run — CODEOWNERS reviewer approval via host
mechanics + follow-up issue link; the PR stays Draft until then): 

## Benchmark (only if a performance claim is made above)
Performance claim: <!-- "none" OR complete every field below -->
- Hardware / OS / power (AC/battery, idle): 
- Input size & precision: 
- Command: 
- Warmup discarded: <!-- how many --> Repetitions: <!-- >=5 -->
- Median:  Range: 

```
<raw output of every repetition>
```

## Category evidence (reviewer confirms triggering against the diff; "none" needs reviewer agreement)
- Visual/UI: <!-- before/after artefacts, or none: -->
- Security/auth/secrets surface: <!-- inputs & auth examined, or none: -->
- Destructive/data changes: <!-- backup taken + rollback command actually tested, or none: -->
- GPU/compute: <!-- device asserted, profiling summary (docs/igpu-compute.md), or none: -->
- Finance/data: <!-- no-look-ahead check run (docs/finance-data.md), or none: -->

## AI disclosure
- AI used: <!-- yes/no --> Tool/session: 
- Generated parts: <!-- files/sections generated, and what a human changed after -->

## Attribution & licence
<!-- Per AGENTS.md §1 decision table. -->
- Case: <!-- owner-default / named-person -->
- Credited author: 
- Commit trailer matches §1 table: [ ]
- [ ] GPL-3.0-or-later header verified per changed file:

| File | Header present / N/A + why |
|---|---|
|  |  |

## Risks / rollback
<!-- What could break; exact revert command/commit. -->

## Reviewer approval (host PR author and prompt-writer: do NOT fill this in)
<!-- Must be a CODEOWNERS maintainer whose HOST account is neither the PR
     host author nor the prompt-writer, via host approval mechanics.
     Credited git authorship alone does not disqualify (see CODEOWNERS
     single-maintainer exception). -->
- Reviewer account:  Approval link/state:  Date: 
- [ ] I read the full diff against the stated scope and spec
- [ ] Evidence blocks are real, current (per-check HEAD SHA matches), and complete
- [ ] No secrets/placeholders/dead code; attribution & GPL headers correct
- Deviations/waivers I am approving: 
