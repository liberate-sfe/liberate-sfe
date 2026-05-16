"""Build a thesis-aligned open dataset landscape from seed accessions."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.open_dataset_landscape_agent import OpenDatasetLandscapeAgent  # noqa: E402
from agents.orchestrator_agent import OrchestratorAgent  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=PROJECT_ROOT / "config" / "workflow_config.yaml",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    orchestrator = OrchestratorAgent(PROJECT_ROOT, args.config)
    thesis_plan = orchestrator.load_structured_file(PROJECT_ROOT / "config" / "thesis_plan.yaml")
    dataset_seeds = orchestrator.load_structured_file(
        PROJECT_ROOT / "config" / "open_dataset_seeds.yaml"
    )
    df = OpenDatasetLandscapeAgent(
        PROJECT_ROOT,
        orchestrator.config,
        thesis_plan,
        dataset_seeds,
        orchestrator.logger,
    ).run()
    print(f"Wrote {len(df)} thesis-aligned dataset candidates")
    print(PROJECT_ROOT / "reports" / "grs3_open_dataset_landscape.md")


if __name__ == "__main__":
    main()

