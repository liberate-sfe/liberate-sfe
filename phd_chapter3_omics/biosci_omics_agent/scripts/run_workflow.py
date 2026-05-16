"""Run the metadata-first Biosciences omics workflow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.orchestrator_agent import OrchestratorAgent  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=PROJECT_ROOT / "config" / "workflow_config.yaml",
        help="Path to workflow config.",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=None,
        help="Override max results per search term per live source.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    orchestrator = OrchestratorAgent(PROJECT_ROOT, args.config)
    summary = orchestrator.run(max_results_override=args.max_results)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

