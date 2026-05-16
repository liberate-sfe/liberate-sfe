# A Metadata-First Biosciences Research-Agent System for Chapter 3 Omics Dataset Discovery

**PhD project:** Omics and Phenotypic Data Integration for Predictive Ecotoxicology and Chemical Risk Assessment  
**Chapter 3:** Mapping Chemical-Induced Transcriptomic Responses Across Resolutions  
**Student:** Feier Shi  
**Affiliation:** School of Biosciences, University of Birmingham — CERJ–PARC Surge Cohort  
**Primary Supervisor:** Dr Jiarui (Albert) Zhou  
**Co-Supervisor:** Prof Luisa Orsini  

## Background

Public toxicogenomics datasets are valuable for predictive ecotoxicology, but they are scattered across repositories, use inconsistent chemical names, and often have incomplete metadata. For Chapter 3, the immediate need is not full modelling yet; it is a reproducible way to identify real public datasets, check whether they are usable, and prioritise a first analysis.

## Aim

Build a modular, metadata-first research-agent system that can discover, organise, audit, rank, and report public omics datasets relevant to chemical exposure, transcriptomic perturbation, phenotype, pathway interpretation, and later transfer to *Daphnia magna*.

## System Design

The system is implemented as lightweight Python agents rather than separate LLM agents. This keeps the first version reproducible and testable while allowing future replacement by LLM-backed agents.

| Workflow stage | Agent output |
| --- | --- |
| Dataset discovery | `data_inventory.csv` |
| Daphnia harvesting | `daphnia_inventory.csv`, `daphnia_shortlist.md` |
| Safe access planning | `download_manifest.csv`, `source_file_audit.csv` |
| Metadata curation | `curated_metadata.csv`, `metadata_quality_report.md` |
| Chemical harmonisation | `chemical_ontology_mapped.csv` |
| Evidence audit | `evidence_audit.csv` |
| Dataset ranking | `top_10_datasets.csv`, `dataset_shortlist.md` |
| Thesis support | weekly update, figure plan, thesis linking, risk report |

## Current Outcome

Latest workflow run: **2026-05-14**  
Search mode: metadata-first; no large raw sequencing files downloaded.

| Metric | Result |
| --- | ---: |
| Public metadata records captured | 25 |
| Daphnia-focused records | 12 |
| Ranked dataset candidates | 25 |
| Chemical ontology rows | 25 |
| Evidence audit rows | 25 |
| GEO/source directories audited | 11 |
| Records with processed-like files detected | 8 |
| Figure suggestions | 23 |
| Thesis links | 25 |
| QA issues from lightweight checks | 0 |

## Top Dataset Candidates

| Rank | Accession | Species | Modality | Stressor / exposure evidence | Processed data evidence | Score |
| ---: | --- | --- | --- | --- | --- | ---: |
| 1 | [GSE131587](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131587) | *Daphnia magna* | Transcriptomics | Single and mixture neuroactive drug responses; PMID 31517487 | Processed supplementary data indicated | 12.0 |
| 2 | [GSE149738](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149738) | *Daphnia magna* | Transcriptomics | Microplastic exposure with apical endpoints | Processed supplementary data indicated | 12.0 |
| 3 | [GSE156769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156769) | *Daphnia magna* | Bulk RNA-seq | Ionic liquid exposure; PMID 33199138 | Processed supplementary data indicated | 12.0 |
| 4 | [GSE245268](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE245268) | *Daphnia magna* | Transcriptomics | PFAS exposure, 24 h; PMID 38450772 | Processed supplementary data indicated | 12.0 |
| 5 | [GSE269991](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269991) | *Daphnia magna* | Bulk RNA-seq / TempO-seq-style transcriptomics | 66.7 to 0.021 uM, 24 h; control evidence | 15 counts-matrix-like files detected | 12.0 |

## Best First Analysis Direction

The strongest first-analysis direction is a *Daphnia magna*-first Chapter 3/5 bridge. GSE245268 and GSE269991 are especially attractive because both involve transcriptomics-based points of departure, explicit chemical exposure, processed supplementary evidence, and direct relevance to predictive ecotoxicology. GSE131587 is valuable as an optional mixture-analysis bridge because it includes single and combined neuroactive drug exposures.

## Planned Chapter 3 Figures

1. Dataset inventory heatmap: repository, modality, species, controls, phenotype, processed-data availability, missing metadata.
2. Daphnia-first shortlist panel: top candidates, chemical class, exposure duration, tissue/cell type, and source evidence.
3. First-analysis volcano plot and heatmap for a confirmed processed expression matrix.
4. Pathway interpretation panel: GO/Reactome/KEGG/toxicology terms, with AOP notes only when evidence-supported.
5. Cross-species transfer panel: direct gene mapping versus pathway-level comparison to *Daphnia magna*.

## Data Integrity Guardrails

- No fabricated accessions.
- Every dataset row must include a source link.
- Confirmed metadata and inferred metadata are kept separate.
- Missing dose, duration, tissue, control, publication, and processed-file evidence are explicitly flagged.
- Large raw FASTQ/BAM/SRA files are not downloaded without explicit approval.
- Repository access uses official metadata APIs, source links, rate limiting, and safe file-list inspection.

## Current Limitations

| Risk category | Current status |
| --- | --- |
| Missing metadata | Still common, especially dose, tissue/cell type, controls, and publication links |
| Processed-data uncertainty | Improved for GEO via supplementary file audit; still limited for SRA and BioStudies |
| Daphnia annotation | Direct *Daphnia* datasets are valuable but require careful gene/pathway annotation handling |
| Cross-repository comparability | Platform, species, and study-design differences require conservative interpretation |
| Biological interpretation | Pathway/AOP links must be evidence-supported and are not inferred from accession titles alone |

## Next Steps

1. Manually verify the top-ranked source records, starting with GSE245268, GSE269991, and GSE131587.
2. Download one small processed count matrix after confirming file size and relevance.
3. Create a reproducible preprocessing notebook for the first dataset.
4. Run a first differential-expression template and generate gene-level results.
5. Convert gene-level response into pathway-level interpretation for Chapter 3.
6. Record uncertainty for any Daphnia transfer or orthology claims.

## Take-Home Message

The current outcome is a working, reproducible, metadata-first research-agent system that can identify real public toxicogenomics datasets, prioritise *Daphnia magna* candidates, flag evidence gaps, and prepare the first Chapter 3 analysis without unsafe or premature large-data downloads.
