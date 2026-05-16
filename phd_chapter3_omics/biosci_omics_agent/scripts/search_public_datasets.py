"""Run only public dataset metadata discovery."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.dataset_discovery_agent import DatasetDiscoveryAgent  # noqa: E402
from agents.orchestrator_agent import OrchestratorAgent  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-results", type=int, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    orchestrator = OrchestratorAgent(PROJECT_ROOT)
    if args.max_results is not None:
        orchestrator.config.setdefault("discovery", {})[
            "max_results_per_term_per_source"
        ] = args.max_results
    logger = logging.getLogger("biosci_omics_agent.discovery_only")
    logger.setLevel(logging.INFO)
    logger.addHandler(logging.StreamHandler())
    agent = DatasetDiscoveryAgent(
        PROJECT_ROOT,
        orchestrator.config,
        orchestrator.search_terms,
        orchestrator.data_sources,
        logger,
    )
    inventory = agent.run()
    print(f"Wrote {len(inventory)} inventory rows to {PROJECT_ROOT / 'data_inventory.csv'}")


if __name__ == "__main__":
    main()

