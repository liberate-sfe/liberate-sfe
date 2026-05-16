# Recommended First Analysis

Use the top-ranked dataset only after opening the source record and confirming controls, dose, duration, sample metadata, and processed expression files.

Recommended first candidate: **GSE269991** from **GEO**.

Why this is a reasonable first screen:

- high Chapter 3 relevance; direct Daphnia relevance; control evidence in metadata; phenotype terms present
- Data type: bulk RNA-seq
- Species: Daphnia magna

Immediate validation steps:

1. Open the source record and confirm that the accession matches the intended study.
2. Confirm that control and treatment samples are clearly labelled.
3. Prefer processed expression matrices or count tables before considering raw data.
4. Record dose, duration, tissue, and phenotype fields in `curated_metadata.csv`.