from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SECRET_RE = re.compile(r"(token|secret|password|private|apikey|api_key)", re.I)

def parse_env(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data

def inspect(example: Path, actual: Path) -> dict[str, list[str]]:
    expected = parse_env(example)
    found = parse_env(actual)
    missing = sorted(set(expected) - set(found))
    extra = sorted(set(found) - set(expected))
    risky = sorted(k for k, v in found.items() if SECRET_RE.search(k) and v and "example" not in v.lower())
    return {"missing": missing, "extra": extra, "risky": risky}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="检查 .env 契约漂移和疑似泄漏")
    parser.add_argument("--example", default=".env.example")
    parser.add_argument("--actual", default=".env")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    report = inspect(Path(args.example), Path(args.actual))
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for key, values in report.items():
            print(f"{key}: {', '.join(values) if values else '-'}")
    return 1 if report["missing"] or report["risky"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
