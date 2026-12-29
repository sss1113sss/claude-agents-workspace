"""Check agent files and look for secrets or personal documents.

Usage: python scripts/check.py [folder]
Prints only file and line, never the secret itself. Exit code 1 if problems are found.
"""
import os
import re
import sys
from pathlib import Path

SECRETS = {
    "Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "Google OAuth secret": r"GOCSPX-[0-9A-Za-z_-]{20,}",
    "Google refresh token": r"1//0[0-9A-Za-z_-]{30,}",
    "Telegram bot token": r"\b\d{8,10}:[0-9A-Za-z_-]{35}(?![0-9A-Za-z_-])",
    "GitHub token": r"gh[pousr]_[0-9A-Za-z]{36}|github_pat_[0-9A-Za-z_]{50,}",
    "AI provider key": r"\b(?:sk|gsk)[-_][0-9A-Za-z_-]{24,}",
    "Private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}
PRIVATE_NAMES = re.compile(
    r"^\.env$|^\.env\.(?!example$)|^client_secret.*\.json$|^token\.json$"
    r"|\.(jks|keystore|p12|pem)$|passport|паспорт|загран|transcript|ielts|(^|[^a-z])sat_\d",
    re.IGNORECASE,
)
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist"}
MAX_BYTES = 5_000_000


def files(root):
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            yield Path(folder) / name


def scan(root):
    problems = []
    for path in files(root):
        rel = path.relative_to(root)
        if PRIVATE_NAMES.search(path.name):
            problems.append(f"{rel}: private file name")
        if path.stat().st_size > MAX_BYTES:
            print(f"note: {rel} is large, content not scanned")
            continue
        text = path.read_bytes().decode("utf-8", errors="ignore")
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRETS.items():
                if re.search(pattern, line):
                    problems.append(f"{rel}:{number}: {label}")
    return problems


def check_agents(root):
    problems = []
    agents = sorted((root / ".claude" / "agents").glob("*.md"))
    guide = root / "CLAUDE.md"
    guide_text = guide.read_text(encoding="utf-8") if guide.exists() else ""
    for path in agents:
        text = path.read_text(encoding="utf-8")
        match = re.match(r"---\n(.*?)\n---\n(.+)", text, re.DOTALL)
        if not match:
            problems.append(f"{path.name}: no frontmatter or empty prompt")
            continue
        fields = dict(
            line.split(": ", 1) for line in match[1].splitlines() if ": " in line
        )
        if fields.get("name") != path.stem:
            problems.append(f"{path.name}: name must be {path.stem}")
        description = fields.get("description", "")
        if not description or ": " in description:
            problems.append(f"{path.name}: description is empty or breaks YAML (': ')")
        if guide_text and f"`{path.stem}`" not in guide_text:
            problems.append(f"{path.name}: not listed in CLAUDE.md")
    return agents, problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    default = Path(__file__).resolve().parent.parent
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
    if not root.is_dir():
        print(f"Folder not found: {root}")
        return 1
    agents, problems = check_agents(root)
    if root == default and not agents:
        problems.append("no agents found")
    problems += scan(root)
    for problem in problems:
        print("PROBLEM", problem)
    print(f"Agents: {len(agents)}. Problems: {len(problems)}.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
