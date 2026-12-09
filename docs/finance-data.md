# Appendix: finance / market-data rules

Applies whenever a task touches market data, backtests, or trading signals.
When in doubt, stop and ask — look-ahead bugs are invisible in backtests and
expensive in production.

## Point-in-time correctness (non-negotiable)

Row timestamps are **not** availability. Every input used for a decision at
`decision_time` must satisfy `available_at ≤ decision_time − execution_latency`:

- Use prices/series **as knowable at t**: no back-adjusted series whose
  factors incorporate future corporate actions; no revised macro values
  that were unknown at t (use vintages available then).
- The tradable universe at t is the listings alive at t — including names
  delisted later (survivorship bias is look-ahead).
- `decision_time` must be **after** the last input bar completes, plus
  latency: a signal from bar t's close/high/low cannot execute at bar t's
  close or an earlier bar-t price. Execution is the next tradable
  open/auction or an explicitly post-decision VWAP window. State the
  bar-labelling convention (left/right-closed), timezone, and session
  calendar.
- **Preprocessing inside the fold, frozen:** scalers/encoders/imputers are
  fitted only on data available before each walk-forward fold starts, then
  frozen for that fold's decisions. Fitting on the whole training period
  and applying it to decisions *inside* that period still leaks.
- **Banned leakage vectors:** centred rolling windows, `bfill`/backward
  interpolation, two-sided resampling/interpolation, any feature reading
  rows after the decision point.
- Point-in-time joins mean: join on `available_at` (never event time),
  backward direction only, with a stated maximum staleness/tolerance and
  the session calendar; forward-fill beyond that bound is prohibited and
  tested.

## Evaluation without leakage

- Walk-forward/expanding windows with **purge ≥ maximum label horizon**
  (and embargo after test folds when labels overlap); features and
  preprocessing refit inside each fold only; overlapping labels/lookbacks
  must not cross fold boundaries.
- Model/hyperparameter selection uses nested time-series CV **inside**
  training data only. Selecting on walk-forward results is meta-level
  leakage. Reserve a final untouched test period.

## Prove no look-ahead (multi-cutoff prefix invariance)

A single end-of-sample mutation is not sufficient. For several cutoffs `k`
(every refit boundary plus sampled decision times): truncate inputs to
rows with `available_at ≤ k` (schema preserved) and separately
perturb/delete all rows after `k`; assert per-decision outputs with
`decision_time ≤ k` match the full-data run within a stated tolerance,
with seeds fixed. Record cutoffs used and tolerance.

## Provided datasets are read-only — verified, not asserted

- Never edit, move, or delete files in a provided dataset directory;
  derived data goes inside the project. Before/after: record a SHA-256
  manifest (`Get-FileHash` in PowerShell), open inputs `rb`, and assert the
  resolved absolute output path is **outside** the dataset directory
  (guards `..`/symlink escapes).
- Deduplicate exact duplicates on `(instrument, timestamp_utc, source)`.
  **Retain all vintages in the stored dataset and resolve the vintage per
  decision inside the point-in-time join** — the latest vintage with
  `available_at ≤ decision_time` (state the source-priority tiebreak).
  Never deduplicate globally to a single vintage before joining: that
  leaks revised values into early decisions. Normalize all timestamps to
  UTC with an explicit DST/session rule. Note source, as-of date, and
  timezone in the PR.

## Reporting

State the information set at decision time, split scheme, purge/embargo,
join staleness bound, and the prefix-invariance check actually run.
