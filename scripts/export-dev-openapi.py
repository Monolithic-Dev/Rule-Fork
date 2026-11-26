"""Export or verify the local-only FastAPI contract snapshot."""

import argparse
import json
from pathlib import Path

from rulefork.api import create_app


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "contracts/dev-slice.openapi.json"
    content = json.dumps(create_app(dev_enabled=True).openapi(), sort_keys=True, indent=2) + "\n"
    if args.check:
        if path.read_text(encoding="utf-8") != content:
            raise SystemExit("Dev OpenAPI snapshot differs")
    else:
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
