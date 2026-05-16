"""Single-cell differential expression template.

This is a scaffold for Scanpy/AnnData inputs. Prefer pseudo-bulk per cell type
for robust chemical-response inference when replicate structure is available.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adata", type=Path, required=True, help="Input .h5ad file.")
    parser.add_argument("--cell-type-column", default="cell_type")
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
    required = {args.cell_type_column, args.condition_column}
    missing = required.difference(adata.obs.columns)
    if missing:
        raise ValueError(f"Missing required obs columns: {sorted(missing)}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for cell_type in sorted(adata.obs[args.cell_type_column].dropna().unique()):
        subset = adata[adata.obs[args.cell_type_column] == cell_type].copy()
        sc.tl.rank_genes_groups(
            subset,
            groupby=args.condition_column,
            method="wilcoxon",
            reference="control",
        )
        out = sc.get.rank_genes_groups_df(subset, group=None)
        safe_cell_type = str(cell_type).replace("/", "_").replace(" ", "_")
        out.to_csv(args.output_dir / f"single_cell_de_{safe_cell_type}.csv", index=False)


if __name__ == "__main__":
    main()

