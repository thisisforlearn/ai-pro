#!/usr/bin/env python3
"""Mechanical docs gate for this starter kit (stdlib only, no dependencies).

Usage: python scripts/check_docs.py [root]   (root defaults to this repo)

Fails (exit 1) on: broken relative Markdown links (including #anchors),
non-allowlisted emails, secret-shaped strings, placeholder markers outside
exact-line allowlisted prohibition sentences, and GPL wording that drifts
from GPL-3.0-or-later. Adopters: replace ALLOWED_EMAILS with your public
addresses. CI runs the BASE branch copy of this script (see
.github/workflows/docs-check.yml) so a PR cannot weaken its own gate;
CODEOWNERS protects scripts/ and .github/workflows/.
"""

import re
import sys
from pathlib import Path

ALLOWED_EMAILS = {"nekomeowpurr@proton.me", "nekosite@proton.me"}

EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LINK_RX = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SECRET_RXS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[posu]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{12,}['\"]"),
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[^\s'\"]{12,}"),
    re.compile(r"\bgtfy[ac]\.[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bntn_[A-Za-z0-9_-]{10,}|\bsk-[A-Za-z0-9_-]{20,}"),
]
PLACEHOLDER_RX = re.compile(
    r"\b(TODO|FIXME|XXX|HACK)\b|NotImplementedError|pass\s+#\s*(later|todo)",
    re.IGNORECASE,
)
# Exact prohibition lines exempt from the placeholder check. A real marker
# on any other line fails; substring-anywhere exemptions are not allowed.
PLACEHOLDER_ALLOW_LINES = {
    "- [ ] No placeholders in any spelling: `TODO`, `FIXME`, `XXX`, `HACK`,",
    "`pass # later`, `raise NotImplementedError`, stub/empty handlers",
    "`git diff $(git merge-base origin/main HEAD)...HEAD | grep -nE 'TODO|FIXME|XXX|HACK|NotImplementedError|return None'`:",
    "[ ] No placeholders, dead code, unused imports, or commented-out blocks",
}
GPL_BAD_RXS = [
    re.compile(r"GPL-3\.0-only", re.IGNORECASE),
    re.compile(r"(?i)\bGPL[ -]?v?3\.0(?!(?:-or-later|\s+or\s+later|\.(?:en\.html|html|txt)\b))"),
    re.compile(r"(?i)\bGPL[ -]?v?3(?!(?:[.\w-]|\s+or\s+later))"),
    re.compile(r"(?i)\bGPL(?:-| )?version 3\.0(?!\s+or\s+later)"),
    re.compile(r"(?i)\bGPL(?:-| )?version 3(?!(?:[.\w]|\s+or\s+later))"),
]
SKIP_DIRS = {".git", "base-check"}  # root-level only (see iter_files)
TEXT_SUFFIXES = {
    ".md", ".yml", ".yaml", ".py", ".rs", ".c", ".cpp", ".h", ".hpp",
    ".js", ".ts", ".sh", ".ps1", ".toml", ".txt", ".json",
}
SKIP_SUFFIXES = {
    ".exe", ".dll", ".so", ".dylib", ".png", ".jpg", ".jpeg", ".gif",
    ".pdf", ".zip", ".ico", ".woff", ".woff2", ".mp4", ".bin",
}
# Files whose canonical FSF text may mention GPL forms without granting.
GPL_EXEMPT_FILES = {"LICENSE"}


def github_slug(heading: str, seen: dict) -> str:
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = slug.replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def heading_slugs(md_path: Path) -> set:
    seen, slugs, in_fence = {}, set(), False
    for line in md_path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif not in_fence and line.startswith("#"):
            slugs.add(github_slug(line.lstrip("#").strip(), seen))
    return slugs


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        parts = path.relative_to(root).parts
        if parts and parts[0] in SKIP_DIRS:
            continue  # only the literal root-level .git / CI base-check dirs
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, ValueError):
            if path.suffix.lower() in TEXT_SUFFIXES or path.suffix == "":
                yield path, None  # fail closed in main()
            continue
        yield path, text


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    errors = []
    slug_cache = {}
    for path, text in iter_files(root):
        rel = path.relative_to(root).as_posix()
        if text is None:
            errors.append(f"{rel}: non-UTF-8 text file (fail closed)")
            continue
        # Pattern-definition exemptions apply ONLY to this checker file
        # itself — never via markers in any other scanned file.
        is_checker_file = rel == "scripts/check_docs.py"
        in_secret_block = False
        in_allow_block = False
        in_def_block = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if is_checker_file and "_RX = re.compile(" in line and line.rstrip().endswith("("):
                in_def_block = True
            is_def_line = is_checker_file and (
                "re.compile" in line or "_RX" in line or "_RXS" in line or in_def_block
            )
            if is_checker_file and ("_RXS = [" in line or "_RXS=[" in line):
                in_secret_block = True
            if is_checker_file and "PLACEHOLDER_ALLOW_LINES = {" in line:
                in_allow_block = True
            for email in EMAIL_RX.findall(line):
                if email.lower() not in ALLOWED_EMAILS:
                    errors.append(f"{rel}:{lineno}: non-allowlisted email {email}")
            if not is_def_line and not in_secret_block:
                for pattern in SECRET_RXS:
                    if pattern.search(line):
                        errors.append(f"{rel}:{lineno}: secret-shaped string")
                        break
                if (
                    PLACEHOLDER_RX.search(line)
                    and not in_allow_block
                    and line.strip() not in PLACEHOLDER_ALLOW_LINES
                ):
                    errors.append(f"{rel}:{lineno}: placeholder marker")
                hf_exempt = rel == "AGENTS.md" and "HF identifier" in line
                if rel not in GPL_EXEMPT_FILES and not hf_exempt:
                    for pattern in GPL_BAD_RXS:
                        if pattern.search(line):
                            errors.append(f"{rel}:{lineno}: GPL wording is not GPL-3.0-or-later")
                            break
            if in_secret_block and line.strip() == "]":
                in_secret_block = False
            if in_allow_block and line.strip().startswith("}"):
                in_allow_block = False
            if in_def_block and line.strip() == ")":
                in_def_block = False
        if path.suffix == ".md":
            for target in LINK_RX.findall(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                dest, _, frag = target.partition("#")
                dest_path = (path.parent / dest).resolve() if dest else path.resolve()
                if dest and not dest_path.exists():
                    errors.append(f"{rel}: broken relative link {target}")
                    continue
                if frag and dest_path.suffix == ".md":
                    if dest_path not in slug_cache:
                        slug_cache[dest_path] = heading_slugs(dest_path)
                    if frag not in slug_cache[dest_path]:
                        errors.append(f"{rel}: broken anchor {target}")
    if errors:
        print("FAIL")
        for error in errors:
            print(error)
        return 1
    print("OK: links/anchors, emails, secrets, placeholders, GPL wording all pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
