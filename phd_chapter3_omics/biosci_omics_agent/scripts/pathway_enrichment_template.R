# Pathway enrichment template.
# Requires: clusterProfiler, org.*.eg.db matching the species, readr.

suppressPackageStartupMessages({
  library(clusterProfiler)
  library(readr)
})

de_path <- "results/differential_expression/bulk_de_results.csv"
output_path <- "results/pathway_analysis/go_enrichment_results.csv"

de <- read_csv(de_path, show_col_types = FALSE)
sig <- subset(de, !is.na(padj) & padj < 0.05)

# Replace this with the correct identifier conversion for the species.
gene_ids <- unique(sig$gene_id)

# Example skeleton only. Choose OrgDb and keyType after confirming species IDs.
# ego <- enrichGO(gene = gene_ids, OrgDb = org.Hs.eg.db, keyType = "ENSEMBL", ont = "BP")
# write_csv(as.data.frame(ego), output_path)

message("Template loaded. Add species-specific identifier mapping before running enrichment.")

