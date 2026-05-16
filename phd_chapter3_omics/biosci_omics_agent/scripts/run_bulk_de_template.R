# Bulk RNA-seq differential expression template.
# Requires: DESeq2, tidyverse.

suppressPackageStartupMessages({
  library(DESeq2)
  library(readr)
})

counts_path <- "data/processed/count_matrix.csv"
metadata_path <- "data/metadata/sample_metadata.csv"
output_path <- "results/differential_expression/bulk_de_results.csv"

counts <- read_csv(counts_path, show_col_types = FALSE)
sample_metadata <- read_csv(metadata_path, show_col_types = FALSE)

gene_ids <- counts[[1]]
count_matrix <- as.matrix(counts[, -1])
rownames(count_matrix) <- gene_ids

stopifnot(all(colnames(count_matrix) %in% sample_metadata$sample_id))
sample_metadata <- sample_metadata[match(colnames(count_matrix), sample_metadata$sample_id), ]

dds <- DESeqDataSetFromMatrix(
  countData = round(count_matrix),
  colData = sample_metadata,
  design = ~ condition
)

dds <- DESeq(dds)
res <- results(dds, contrast = c("condition", "treated", "control"))
res_df <- as.data.frame(res)
res_df$gene_id <- rownames(res_df)
write_csv(res_df, output_path)

