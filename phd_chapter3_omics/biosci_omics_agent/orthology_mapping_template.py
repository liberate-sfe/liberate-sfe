"""Orthology mapping scaffold for later Daphnia transfer work.

This template records mapping provenance and uncertainty. It does not claim
orthology without a documented external source.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-genes", type=Path, required=True)
    parser.add_argument("--mapping-table", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("data/metadata/orthology_mapped_genes.csv"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    genes = pd.read_csv(args.input_genes)
    mapping = pd.read_csv(args.mapping_table)
    required_mapping_columns = {
        "source_gene_id",
        "source_species",
        "daphnia_gene_id",
        "mapping_source",
        "mapping_confidence",
    }
    missing = required_mapping_columns.difference(mapping.columns)
    if missing:
        raise ValueError(f"Mapping table missing required columns: {sorted(missing)}")
    merged = genes.merge(mapping, left_on="gene_id", right_on="source_gene_id", how="left")
    merged["mapping_status"] = merged["daphnia_gene_id"].notna().map(
        {True: "mapped", False: "unmapped"}
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()

