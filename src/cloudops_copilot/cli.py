"""CLI for generating a Markdown incident brief from a JSON alert."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .triage import render_incident_markdown, triage_alert


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate an explainable incident brief.")
    parser.add_argument("alert", type=Path, help="Path to alert JSON")
    parser.add_argument("--output", type=Path, default=Path("incident.md"), help="Output Markdown path")
    args = parser.parse_args()

    alert = json.loads(args.alert.read_text())
    result = triage_alert(alert)
    args.output.write_text(render_incident_markdown(alert, result))
    print(f"Wrote {args.output} ({result.severity}, {result.matched_runbook})")


if __name__ == "__main__":
    main()

