# Appendix: verification ladder

Run the ladder for the language you touched. Apply safe automatic fixes
first (clean tree, scoped to changed files), then re-run until green.
**Fail-stop:** in PowerShell check `$LASTEXITCODE` after every native
command (or chain with `&&` on PowerShell 7+); in bash run a script file
starting `set -euo pipefail`. A step counts as passed only if *its own*
exit code was 0 — findings must make the exit code non-zero
(`--warnings-as-errors`, `--error-exitcode`, `--no-tests=error` below).
Anything not run is `Not run: <reason>` → Draft PR + waiver (AGENTS.md §5).

## Smoke test (all languages)

Build succeeds; the changed path runs once end-to-end on a **named** trivial
input. For each edge case (empty input, missing file, bad argument) record:
exact input, expected exit code, expected stdout/stderr, timeout — then
actual vs expected. "Gracefully" without those fields is not evidence.

## Rust

`cargo clippy --fix` refuses a dirty tree, and `cargo fmt` *dirties* the
tree whenever formatting changes anything — so the order matters. Commit a
checkpoint first, format, commit again, then `--fix`, commit again, and run
the full **non-mutating** ladder once on the final HEAD (evidence bound to
that SHA). Outside a VCS add `--allow-no-vcs` to the `--fix` line explicitly
and say so in the PR; alternatively `git add` + `--allow-staged` with the
staged diff recorded in the PR:

Phase A — mutating fixes, with a checkpoint commit between each step
(amend/squash these checkpoints before opening the PR; only the final
HEAD's tree is evidence):

```powershell
git status
cargo check --all-targets
cargo fmt
git add -A
git commit -m "checkpoint: cargo fmt"
cargo clippy --fix --all-targets
git add -A
git commit -m "checkpoint: clippy fixes"
```

Phase B — the final, non-mutating ladder, run once on the final HEAD:

```powershell
cargo clippy --all-targets -- -D warnings
cargo nextest run --workspace
cargo test --doc
```

`cargo nextest` does **not** run doctests — it is not interchangeable with
`cargo test`. If nextest is unavailable, run `cargo test` (includes
doctests) and report `Not run: cargo-nextest unavailable; ran cargo test`.
For unsafe code: `cargo +nightly miri test` where Miri is supported.
ASan is nightly-only and Linux/CI practical (bash, not PowerShell —
`-Zbuild-std` needs an explicit target triple):

```bash
RUSTFLAGS='-Zsanitizer=address' cargo +nightly build -Zbuild-std --target x86_64-unknown-linux-gnu
```

Elsewhere report `Not run: Rust sanitizers unsupported on this platform`.
Do not pass clang-style `-fsanitize=...` to stable rustc.

## Python

Call the **project venv's executables directly** (activation breaks under
PowerShell's default execution policy and is unnecessary). Scope fixes to
changed files — examples below use concrete filenames; substitute your
changed `.py` files, never a `<placeholder>` (PowerShell cannot parse
angle brackets) and never bare `ruff .`, which creates drive-by churn.
Use the ONE checker pinned in `pyproject.toml` — do not substitute a
different checker to pick the passing one:

```powershell
.\.venv\Scripts\ruff.exe check --fix src\export.py tests\test_export.py
.\.venv\Scripts\ruff.exe format --check src\export.py tests\test_export.py
.\.venv\Scripts\ty.exe check
.\.venv\Scripts\python.exe -m pytest
```

If pyright is the pinned checker, run `.\.venv\Scripts\pyright.exe`
instead of `ty.exe` — whichever is pinned, stated in the PR. Never bare
`pytest`: `python -m pytest` keeps the interpreter unambiguous. Python
has no sanitizer step; say so rather than implying one ran.

## C++

Fresh build dir, both languages' flags **and** linker flags (CXX-only flags
miss C units and shared/module links), compilation database exported, and
the compiler named — GNU-style flags need clang/gcc; MSVC needs its own
spellings and has no UBSan:

```powershell
cmake -S . -B build-asan -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_C_FLAGS='-Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=undefined' -DCMAKE_CXX_FLAGS='-Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=undefined' -DCMAKE_EXE_LINKER_FLAGS='-fsanitize=address,undefined' -DCMAKE_SHARED_LINKER_FLAGS='-fsanitize=address,undefined' -DCMAKE_MODULE_LINKER_FLAGS='-fsanitize=address,undefined' -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build-asan
clang-tidy -p build-asan --warnings-as-errors='*' src\widget.cpp
$env:UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1'
ctest --test-dir build-asan --output-on-failure --no-tests=error
```

If your generator differs or `build-asan` was configured differently,
delete it and reconfigure — never reuse a mismatched build dir. The cache
flags above are the pasteable example; if the project already sets
`-Wall -Wextra -Werror` via `target_compile_options()` on its own targets,
drop those from the cache flags to avoid duplicates and third-party
poisoning. Windows + MSVC (default Visual Studio generator, no UBSan),
full pasteable form:

```powershell
cmake -S . -B build-msvc -DCMAKE_C_FLAGS='/W4 /WX /fsanitize=address' -DCMAKE_CXX_FLAGS='/W4 /WX /fsanitize=address'
cmake --build build-msvc
ctest --test-dir build-msvc --output-on-failure --no-tests=error
```

State which toolchain actually ran.
`--no-tests=error` needs CMake ≥ 3.26; older: paste `ctest -N` output and
assert a non-zero test count in the PR. `-fno-sanitize-recover=undefined`
+ `UBSAN_OPTIONS` are required — default UBSan recovers and exits 0.

## C

Same flag/toolchain rules as C++. Compile the project's test runner
explicitly (example shape — substitute your real files; Unity needs
`unity.c` + your test mains + the sources under test) and record its exit
code; "it compiled + cppcheck" is not a test:

Note (all three matter): the sanitizer flags are **quoted** — in
PowerShell a bare comma is the array operator and the line will not parse;
the test link contains **library sources only** (`src\main.c` would clash
with the test runner's `main`); and `build\` is created first:

```powershell
New-Item -ItemType Directory -Force build | Out-Null
clang -std=c11 -Wall -Wextra -Werror '-fsanitize=address,undefined' '-fno-sanitize-recover=undefined' -Isrc -Itests src\util.c tests\unity.c tests\test_main.c -o build\tests.exe
.\build\tests.exe
cppcheck --enable=all --error-exitcode=1 -Isrc -Itests src tests
```

cppcheck without `--error-exitcode=1` exits 0 on findings and proves
nothing. (With CMake, `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` plus
`--project=compile_commands.json` is an equivalent alternative.)

## Honest benchmarks

Actual measured runs only, with: exact command, hardware, input size,
precision, power state (AC/battery), machine otherwise idle, warmup runs
discarded, **≥5 timed repetitions reporting median and range**. Identical
hardware/inputs/precision for before/after. On thermally throttling
laptops a single run is noise, not a result.
