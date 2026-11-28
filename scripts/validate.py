#!/usr/bin/env python3
"""Validate the governance kit: links, prompt/agent wiring, and the installer.

    python3 scripts/validate.py

Checks, with no dependencies beyond the standard library:
  1. every relative Markdown link and backticked kit path points at a file that exists;
  2. every prompt/agent file with front matter has a closed `---` block, and every
     prompt's `agent:` names an agent defined in .github/agents/;
  3. install.sh copies the kit into an empty repository and is safe to re-run.
Exits non-zero with one line per problem.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
KIT_PATH = re.compile(r"`((?:\.github|\.ai)/[\w./-]+\.(?:md|yml))`")
CREATES = re.compile(r"\bcreate\b|\*\*File\*\*:", re.I)
AGENT_FIELD = re.compile(r"^agent:\s*['\"]?([\w-]+)", re.M)
SKIP_DIRS = {".git", "node_modules"}


def markdown_files() -> list[Path]:
    return [p for p in ROOT.rglob("*.md") if not SKIP_DIRS & set(p.relative_to(ROOT).parts)]


def check_links(problems: list[str]) -> None:
    for md in markdown_files():
        text = md.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:", target):  # http:, https:, mailto:
                continue
            if not (md.parent / target).resolve().exists():
                problems.append(f"{md.relative_to(ROOT)}: broken link -> {target}")
        # Backticked kit paths are resolved against the repo root, where the kit is installed.
        if "examples" in md.relative_to(ROOT).parts:
            continue
        for line in text.splitlines():
            # Lines that tell the reader to create a file name it before it exists.
            if CREATES.search(line):
                continue
            for target in KIT_PATH.findall(line):
                if "XXX" not in target and not (ROOT / target).exists():
                    problems.append(f"{md.relative_to(ROOT)}: missing kit file -> {target}")


def check_front_matter(problems: list[str]) -> None:
    agents = {p.name.removesuffix(".agent.md") for p in (ROOT / ".github" / "agents").glob("*.agent.md")}
    for path in sorted((ROOT / ".github").glob("*/*.md")):
        if path.parent.name not in {"prompts", "agents"}:
            continue
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        end = text.find("\n---", 3)
        if end == -1:
            problems.append(f"{path.relative_to(ROOT)}: front matter is not closed with ---")
            continue
        for agent in AGENT_FIELD.findall(text[:end]):
            if agent not in agents:
                problems.append(f"{path.relative_to(ROOT)}: agent '{agent}' is not defined in .github/agents/")


def check_installer(problems: list[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        for attempt in ("first", "second"):
            result = subprocess.run(["bash", str(ROOT / "install.sh"), tmp], capture_output=True, text=True)
            if result.returncode != 0:
                problems.append(f"install.sh failed on {attempt} run: {result.stderr.strip()}")
                return
        for required in (".github/copilot-instructions.md", ".github/governance/README.md",
                         ".github/governance/constitution/evidence-ladder.md", ".ai/decision-records/TEMPLATE.md"):
            if not (Path(tmp) / required).is_file():
                problems.append(f"install.sh did not install {required}")
        if "0 file(s) copied" not in result.stdout:
            problems.append("install.sh is not idempotent: second run copied files without --force")


def main() -> int:
    problems: list[str] = []
    check_links(problems)
    check_front_matter(problems)
    check_installer(problems)
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s)" if problems else "kit is valid")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
