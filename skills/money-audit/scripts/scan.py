#!/usr/bin/env python3
"""List lines worth reading in an audit. These are leads, not findings.

    python3 scan.py PROJECT [--max 12] [--json]

It reads text files only. It runs nothing from the project, uses no network, and hides
anything that looks like a secret. It can't see missing code, so a rule with no leads
is a question to follow up, not a pass.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git", ".hg", "node_modules", "vendor", "dist", "build", "out", "target", "coverage", "__pycache__",
    ".venv", "venv", "env", ".next", ".nuxt", ".svelte-kit", ".turbo", ".cache", ".idea", ".vscode", "Pods",
}
CODE = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rb", ".php", ".go", ".java", ".kt", ".cs", ".rs",
    ".ex", ".exs", ".swift", ".dart", ".scala", ".sql", ".prisma", ".graphql", ".vue", ".svelte",
}
PAGES = {".html", ".erb", ".blade", ".twig", ".astro", ".md", ".mdx", ".yml", ".yaml", ".toml", ".json"}
MAX_BYTES = 1_000_000
COMMENT = re.compile(r"^\s*(#|//|/?\*|--|<!--|;)")
CORE = re.compile(
    r"bill|payment|checkout|subscri|stripe|paystack|flutterwave|paddle|lemon|braintree|paypal|adyen|mollie"
    r"|revenuecat|refund|credit|wallet|ledger|pricing|price|plan|trial|invoic|money|currency|entitle|membership", re.I)
SECRET = re.compile(
    r"(sk|pk|rk|whsec|FLWSECK|FLWPUBK)[_-][A-Za-z0-9_\-]{8,}"
    r"|(?i:(?<=secret)|(?<=password)|(?<=api_key)|(?<=apikey)|(?<=token))[\"']?\s*[:=]\s*[\"'][^\"']{6,}[\"']"
)


def load_patterns():
    path = Path(__file__).resolve().parent / "patterns.json"
    rules = json.loads(path.read_text(encoding="utf-8"))
    for rule in rules:
        rule["compiled"] = [re.compile(p, re.IGNORECASE) for p in rule["patterns"]]
    return rules


def files(root):
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(folder) / name
            if path.suffix not in CODE | PAGES or name.endswith((".min.js", "lock.json", "lock.yaml")):
                continue
            if path.is_symlink() or path.stat().st_size > MAX_BYTES:
                continue
            yield path


def is_test(path):
    parts = {p.lower() for p in path.parts[:-1]}
    name = path.name.lower()
    return bool(parts & {"test", "tests", "__tests__", "spec", "specs", "e2e", "fixtures"}) or bool(
        re.search(r"(^test_|_test\.|\.test\.|\.spec\.|_spec\.)", name))


def scan(root, rules):
    found = {rule["id"]: [] for rule in rules}
    count = 0
    for path in files(root):
        relative = path.relative_to(root)
        if is_test(relative):
            continue
        count += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            if len(line) > 2000 or COMMENT.match(line):
                continue
            for rule in rules:
                if path.suffix in PAGES and not rule.get("pages"):
                    continue
                if any(p.search(line) for p in rule["compiled"]):
                    shown = SECRET.sub("[hidden]", line.strip())[:160]
                    found[rule["id"]].append({"file": str(relative), "line": number, "text": shown})
    return count, found


def rank(found):
    """Score each file by how many different rules it touches. Billing code touches most of them."""
    touched = {}
    for rule_id, leads in found.items():
        for lead in leads:
            touched.setdefault(lead["file"], set()).add(rule_id)
    score = {}
    for name, rules in touched.items():
        path = Path(name)
        score[name] = len(rules) + (4 if CORE.search(path.stem) else 0) - (6 if path.suffix in PAGES else 0)
    return score


def spread(leads, limit, score):
    """Show a few lines from each of the most relevant files, not many lines from one."""
    by_file = {}
    for lead in sorted(leads, key=lambda lead: (-score[lead["file"]], lead["file"], lead["line"])):
        by_file.setdefault(lead["file"], []).append(lead)
    picked = []
    while by_file and len(picked) < limit:
        for name in list(by_file):
            picked.append(by_file[name].pop(0))
            if not by_file[name]:
                del by_file[name]
            if len(picked) == limit:
                break
    return sorted(picked, key=lambda lead: (-score[lead["file"]], lead["file"], lead["line"]))


def main():
    parser = argparse.ArgumentParser(description="List lines worth reading in an audit.")
    parser.add_argument("project")
    parser.add_argument("--max", type=int, default=12, help="leads to show for each rule (default 12)")
    parser.add_argument("--json", action="store_true", help="print every lead as JSON")
    args = parser.parse_args()

    root = Path(args.project).resolve()
    if not root.is_dir():
        sys.exit(f"Not a folder: {root}")
    rules = load_patterns()
    count, found = scan(root, rules)
    score = rank(found)
    first = sorted(score, key=lambda name: (-score[name], name))[:12]
    if args.json:
        print(json.dumps({"files": count, "start_with": first, "leads": found}, indent=2))
        return
    print(f"Read {count} files. These are leads to read, not findings. Tests are left out.\n")
    print("Read these files first. They touch the most rules:")
    for name in first:
        print(f"   {name}")
    print()
    for rule in rules:
        leads = found[rule["id"]]
        print(f"## {rule['id']} {rule['name']}: {len(leads)} leads")
        print(f"   {rule['ask']}")
        for lead in spread(leads, args.max, score):
            print(f"   {lead['file']}:{lead['line']}  {lead['text']}")
        if len(leads) > args.max:
            print(f"   ... and {len(leads) - args.max} more. Use --max or --json to see them.")
        if not leads:
            print("   Nothing matched. Is it missing, or written another way?")
        print()


if __name__ == "__main__":
    main()
