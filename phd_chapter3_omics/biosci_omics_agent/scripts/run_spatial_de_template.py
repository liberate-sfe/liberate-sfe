"""Spatial transcriptomics differential expression template."""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adata", type=Path, required=True, help="Input spatial AnnData .h5ad.")
    parser.add_argument("--region-column", default="region")
    parser.add_argument("--condition-column", default="condition")
    parser.add_argument("--output-dir", type=Path, default=Path("results/differential_expression"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        import scanpy as sc
    except ModuleNotFoundError as exc:
        raise SystemExit("Install scanpy before running this template.") from exc

    adata = sc.read_h5ad(args.adata)
    for column in [args.region_column, args.condition_column]:
        if column not in adata.obs.columns:
            raise ValueError(f"Missing required obs column: {column}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for region in sorted(adata.obs[args.region_column].dropna().unique()):
        subset = adata[adata.obs[args.region_column] == region].copy()
        sc.tl.rank_genes_groups(
            subset,
            groupby=args.condition_column,
            method="wilcoxon",
            reference="control",
        )
        out = sc.get.rank_genes_groups_df(subset, group=None)
        safe_region = str(region).replace("/", "_").replace(" ", "_")
        out.to_csv(args.output_dir / f"spatial_de_{safe_region}.csv", index=False)


if __name__ == "__main__":
    main()

