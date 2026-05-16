# Microarray differential expression template.
# Requires: limma, readr.

suppressPackageStartupMessages({
  library(limma)
  library(readr)
})

expression_path <- "data/processed/microarray_expression.csv"
metadata_path <- "data/metadata/sample_metadata.csv"
output_path <- "results/differential_expression/microarray_de_results.csv"

expr <- read_csv(expression_path, show_col_types = FALSE)
sample_metadata <- read_csv(metadata_path, show_col_types = FALSE)

gene_ids <- expr[[1]]
expr_matrix <- as.matrix(expr[, -1])
rownames(expr_matrix) <- gene_ids

stopifnot(all(colnames(expr_matrix) %in% sample_metadata$sample_id))
sample_metadata <- sample_metadata[match(colnames(expr_matrix), sample_metadata$sample_id), ]

design <- model.matrix(~ 0 + condition, data = sample_metadata)
colnames(design) <- gsub("^condition", "", colnames(design))
fit <- lmFit(expr_matrix, design)
contrast_matrix <- makeContrasts(treated - control, levels = design)
fit2 <- eBayes(contrasts.fit(fit, contrast_matrix))
results <- topTable(fit2, number = Inf, sort.by = "P")
results$gene_id <- rownames(results)
write_csv(results, output_path)

