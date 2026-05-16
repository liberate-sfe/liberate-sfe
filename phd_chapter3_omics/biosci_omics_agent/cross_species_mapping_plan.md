# Cross-Species Mapping Plan

Goal: support later transfer from data-rich organisms to *Daphnia magna* without overclaiming direct gene conservation.

## Strategy

1. Start with source species that have strong annotation and toxicogenomics depth, such as human, mouse, rat, and zebrafish.
2. Map genes to stable identifiers before orthology lookup.
3. Use direct orthologs where supported by a documented database.
4. Prefer pathway-level comparison when one-to-one orthology is weak or missing.
5. Record unmapped genes and ambiguous many-to-many mappings.

## Daphnia-Specific Constraints

- Annotation depth is lower than for mammalian model organisms.
- Some toxicology pathways may be conserved at process level but not gene-symbol level.
- Pathway databases may not cover *Daphnia magna* directly.

## Evidence Rules

- Keep database name, version/date, and query parameters for every mapping.
- Separate direct ortholog evidence from pathway-level inference.
- Do not treat missing annotation as absence of biology.