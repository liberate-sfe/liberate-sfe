# A Metadata-First Research-Agent Framework for Open Toxicogenomic Dataset Discovery in Predictive Ecotoxicology

**Working manuscript draft for GRS3 / thesis planning**

**Feier Shi**  
School of Biosciences, University of Birmingham  
CERJ-PARC Surge Cohort  

**Primary Supervisor:** Dr Jiarui (Albert) Zhou  
**Co-Supervisor:** Prof Luisa Orsini  

## Manuscript Status

This is a working draft generated from the current project outputs. It is intended as a foundation for supervisor discussion, GRS3 planning, and future Chapter 3 methods/results development. It should not be submitted or treated as a final thesis chapter without manual checking, literature review, and further analysis.

## Title

A metadata-first research-agent framework for identifying open omics datasets for predictive ecotoxicology and chemical risk assessment

## Abstract

Chemical risk assessment increasingly requires mechanistic evidence that connects exposure to molecular perturbation, tissue or cell-type response, phenotype, and adverse outcome relevance. Public toxicogenomic datasets provide a valuable evidence base for this task, but their reuse is limited by fragmented repository metadata, inconsistent chemical naming, variable data modalities, and uncertain availability of processed expression matrices. This study describes the first implementation of a modular, metadata-first research-agent framework developed for a Biosciences PhD project on omics and phenotypic data integration for predictive ecotoxicology and chemical risk assessment. The focal long-term application is transfer to *Daphnia magna*, an ecologically important sentinel species.

The framework uses lightweight Python agents to search public repositories, build dataset inventories, standardise metadata, harmonise chemical names, audit evidence, inspect source file listings safely, rank datasets, and generate supervisor-readable reports. The system prioritises metadata search and small reproducible examples, while preventing large raw FASTQ, BAM, or SRA downloads unless explicitly approved. In the current run, the workflow captured 25 public metadata records, including 12 *Daphnia*-focused records, generated 25 ranked dataset candidates, audited 25 evidence records, and produced 23 figure suggestions with no lightweight QA issues. A thesis-aligned open dataset landscape further evaluated 20 seeded public resources, of which 18 GEO accessions were verified through NCBI metadata and 2 external resources were retained as traceable manual follow-up sources.

The highest-priority thesis candidates include *Daphnia magna* transcriptomic datasets for single and combined neuroactive drug exposure (GSE131587), microplastic exposure with apical endpoints (GSE149738), ionic liquid exposure (GSE156769), PFAS exposure (GSE245268), and chemical transcriptomic points of departure for Great Lakes contaminants (GSE269991). A spatial transcriptomics and single-nuclei RNA-seq mouse TCDD dataset (GSE206294) was identified as a useful methods bridge for cross-resolution analysis. The framework therefore provides a reproducible starting point for Chapter 3 dataset selection and for later transfer to *Daphnia magna*, while explicitly flagging remaining evidence gaps in dose, controls, tissue or cell type, processed data availability, and publication links.

## Keywords

Predictive ecotoxicology; toxicogenomics; transcriptomics; *Daphnia magna*; public datasets; metadata curation; chemical risk assessment; research agents; New Approach Methodologies; cross-species transfer

## 1. Introduction

Chemical exposure can perturb biological systems across multiple levels of organisation, from molecular signalling and gene expression to cell-type-specific disruption, tissue-region response, organ-level change, organismal phenotype, and adverse outcomes. Predictive ecotoxicology aims to use such mechanistic evidence to improve chemical risk assessment, especially where traditional apical endpoint testing is slow, costly, or insufficiently informative for emerging contaminants. Omics technologies are central to this transition because they can capture early molecular perturbation before overt phenotypic damage is observed.

However, public omics data are difficult to reuse in practice. Chemical perturbation studies are distributed across repositories such as GEO, SRA, BioStudies, ArrayExpress, Expression Atlas, Single Cell Expression Atlas, and specialist toxicogenomics resources. Dataset metadata often differ in species names, exposure terminology, control labels, dose units, tissue descriptions, and file availability. This creates a practical bottleneck before biological analysis can even begin: a researcher must first determine whether a dataset is real, public, traceable, relevant, and feasible to analyse.

This bottleneck is particularly important for a Biosciences PhD project focused on omics and phenotypic data integration for predictive ecotoxicology and chemical risk assessment. The thesis uses *Daphnia magna* as the focal sentinel species, while also considering data-rich systems such as human-relevant models, mouse, rat, fish, and *Drosophila melanogaster* where they can provide transferable mechanistic information. The thesis requires a computational framework that can connect chemical exposure to transcriptomic perturbation, pathway response, tissue or cell-type response, phenotype, adverse outcome relevance, and eventual *Daphnia* transfer.

The first research milestone is therefore not full modelling, but dataset discovery and evidence audit. This paper describes a metadata-first research-agent framework designed to support that milestone.

## 2. Thesis Context and Study Aim

The overall thesis aim is to develop a computational framework for integrating omics and phenotypic data to support predictive ecotoxicology and chemical risk assessment. Within this aim, Chapter 3 focuses on mapping chemical-induced transcriptomic responses across resolutions. The intended analysis will use public datasets to investigate how chemical exposure changes transcriptomic profiles across bulk, single-cell, and spatial transcriptomic resolutions, and where possible across species.

The aim of the present framework is to provide a reproducible system that can:

1. Discover public chemical-perturbation omics datasets.
2. Build a traceable dataset inventory.
3. Curate and harmonise metadata.
4. Standardise chemical names and stressor labels.
5. Audit evidence, including accession validity, source links, publication links, and missing metadata.
6. Inspect source file listings without downloading large raw data.
7. Rank datasets for Chapter 3 feasibility and *Daphnia magna* transfer relevance.
8. Generate supervisor-readable reports, figure plans, and thesis-linking summaries.

The system is intentionally conservative. It does not fabricate accessions, does not download large raw sequencing files, and does not infer biological conclusions from metadata alone.

## 3. Methods

### 3.1 Framework Design

The system is implemented as a modular Python project named `biosci_omics_agent`. Agents are Python classes rather than separate large language model agents. This makes the first version testable, reproducible, and easy to inspect. Each agent has a defined input and output, while the overall workflow is coordinated by an orchestrator.

The main agents are:

- `DatasetDiscoveryAgent`: searches public metadata sources and builds `data_inventory.csv`.
- `DaphniaDataHarvesterAgent`: performs *Daphnia magna*-focused discovery and writes a Daphnia shortlist.
- `DataAccessAgent`: builds safe download manifests and audits source file listings without downloading raw data.
- `MetadataCurationAgent`: standardises species, modality, controls, dose, duration, and missing metadata fields.
- `ChemicalOntologyAgent`: standardises chemical names and synonyms such as PFAS, PFOA, cadmium, TCDD, pesticide, and heavy metal.
- `EvidenceAuditAgent`: checks accession patterns, source links, paper links, and missing metadata.
- `DatasetRankingAgent`: ranks datasets according to Chapter 3 relevance, processed data availability, controls, metadata quality, and *Daphnia* transfer value.
- `FigurePlanningAgent`: proposes thesis figures from metadata and analysis readiness.
- `ThesisLinkingAgent`: links datasets to thesis aims and research questions.
- `RiskAndLimitationAgent`: flags missing metadata, small samples, unclear controls, processed data uncertainty, and annotation limitations.
- `SupervisorReportAgent`: generates concise weekly updates.
- `OpenDatasetLandscapeAgent`: verifies thesis-aligned seed accessions and maps them to Chapters 3, 4, and 5.

### 3.2 Data Sources

The workflow uses metadata-first access to public repositories. Live searches currently include:

- NCBI GEO DataSets through E-utilities.
- NCBI SRA through E-utilities.
- EMBL-EBI BioStudies / ArrayExpress API search.

Additional sources are prepared as traceable follow-up searches rather than scraped aggressively:

- Expression Atlas.
- Single Cell Expression Atlas.
- LINCS / L1000.
- Comparative Toxicogenomics Database.
- 10x Genomics public spatial datasets.
- Daphnia community and genome resources.

### 3.3 Search Strategy

The search strategy is driven by configuration files rather than hard-coded local paths. Core search terms include:

- `Daphnia magna transcriptomics chemical exposure`
- `Daphnia magna RNA-seq pesticide`
- `Daphnia magna toxicogenomics`
- `chemical exposure RNA-seq`
- `toxicogenomics RNA-seq`
- `PFAS transcriptomics`
- `pesticide transcriptomics`
- `heavy metal exposure RNA-seq`
- `endocrine disruptor transcriptomics`
- `single-cell toxicogenomics`
- `spatial transcriptomics chemical exposure`

The GRS3 thesis dataset landscape additionally uses seed accessions selected for Chapter 3, Chapter 4, Chapter 5, and optional mixture analysis. These seed accessions are verified through official metadata where possible.

### 3.4 Metadata Fields

The dataset inventory uses a standard schema with the following core fields:

- dataset ID
- database
- accession
- species
- tissue or cell type
- data type
- chemical or stressor
- exposure dose
- exposure duration
- control availability
- sample size
- platform
- raw data availability
- processed data availability
- phenotype availability
- spatial information availability
- relevance to Chapter 3
- relevance to *Daphnia* transfer
- limitations
- source link
- evidence notes

Additional enriched fields include supplementary file types, FTP links, BioProject IDs, PMID, DOI, publication links, processed file counts, processed file names, and source file audit status.

### 3.5 Safe Source File Audit

The `DataAccessAgent` inspects public GEO supplementary directory listings and classifies file names as processed-like, raw-like, or other. Processed-like files include count matrices, expression matrices, normalised expression files, CSV, TSV, TXT, and spreadsheet files. Raw-like files include FASTQ, BAM, SRA, CRAM, and raw archive files. The audit records candidate file URLs but does not download expression matrices or raw sequencing data.

This design supports reproducible dataset feasibility assessment while respecting the rule that large raw sequencing files should not be downloaded without explicit approval.

### 3.6 Ranking and Risk Assessment

Datasets are ranked using evidence relevant to the thesis:

- chemical exposure relevance
- clear control or treatment design
- sufficient sample size
- processed expression availability
- metadata quality
- species or tissue relevance
- support for bulk, single-cell, or spatial comparison
- potential relevance to *Daphnia magna* transfer
- biological interpretability
- feasibility for a first PhD analysis

Risks are scored separately. A dataset can rank highly while still requiring manual confirmation if dose, tissue, controls, or publication evidence are incomplete.

## 4. Results

### 4.1 Workflow Outputs

The latest metadata-first workflow produced the following outputs:

| Output category | Count |
| --- | ---: |
| Public metadata records captured | 25 |
| *Daphnia*-focused records | 12 |
| Download manifest records | 25 |
| Chemical ontology rows | 25 |
| Evidence audit rows | 25 |
| Ranked records | 25 |
| Figure suggestions | 23 |
| Thesis links | 25 |
| Risk records | 25 |
| Lightweight QA issues | 0 |

Large raw downloads were disabled throughout the workflow.

### 4.2 Top Dataset Candidates from the Automated Workflow

The automated workflow ranked the following as the top five candidates:

| Rank | Accession | Database | Score | Notes |
| ---: | --- | --- | ---: | --- |
| 1 | GSE269991 | GEO | 20.0 | *Daphnia magna* chemical transcriptomic points of departure; processed count-matrix-like files detected |
| 2 | GSE13866 | GEO | 18.5 | *Daphnia magna* nickel and binary metal mixture microarray exposure |
| 3 | GSE150821 | GEO | 17.5 | *Daphnia magna* herbicide paraquat sensitivity and RNA-seq |
| 4 | GSE284246 | GEO | 17.0 | Pesticide or nanoagrochemical exposure in *Enchytraeus crypticus* |
| 5 | GSE329346 | GEO | 16.75 | Chemical exposure and kidney model candidate with single-cell or RNA-seq relevance |

GSE269991 was especially strong because the metadata indicated *Daphnia magna*, chemical exposure, dose range, 24 h duration, control evidence, phenotype terms, and multiple processed count-matrix-like supplementary files.

### 4.3 Thesis-Aligned Open Dataset Landscape

A separate GRS3-aligned dataset landscape evaluated 20 public-source candidates. Eighteen GEO accessions were verified through NCBI GEO E-utilities. Two non-GEO or external sources were retained as traceable manual follow-up sources.

The highest-priority GRS3-aligned candidates were:

| Rank | Accession | Species | Data type | Thesis relevance | Evidence |
| ---: | --- | --- | --- | --- | --- |
| 1 | GSE131587 | *Daphnia magna* | transcriptomics | Chapter 3, mixture extension, Chapter 5 | processed data indicated; control evidence; n=15; PMID 31517487 |
| 2 | GSE149738 | *Daphnia magna* | transcriptomics | Chapter 3, Chapter 5 | processed data indicated; control evidence; n=20 |
| 3 | GSE156769 | *Daphnia magna* | bulk RNA-seq | Chapter 3, Chapter 5 | processed data indicated; control evidence; n=12; PMID 33199138 |
| 4 | GSE245268 | *Daphnia magna* | transcriptomics | Chapter 3, Chapter 5 | PFAS exposure; processed data indicated; control evidence; n=392; PMID 38450772 |
| 5 | GSE269991 | *Daphnia magna* | bulk RNA-seq | Chapter 3, Chapter 5 | chemical exposure; processed data indicated; control evidence; n=335 |
| 9 | GSE206294 | *Mus musculus* | spatial transcriptomics | Chapter 3, Chapter 4 | TCDD; single-nuclei and spatial transcriptomics; PMID 36222588 |
| 12 | GSE139944 | *Mus musculus* | single-cell RNA-seq | Chapter 3 | single-cell chemical perturbation candidate; PMID 31806696 |

This landscape suggests that a *Daphnia*-first Chapter 3/5 bridge is feasible using public transcriptomic data, while GSE206294 and GSE139944 provide useful cross-resolution method-development resources.

### 4.4 Source File Audit

The source file audit inspected 11 GEO/source directories and found 8 records with processed-like supplementary files. For example:

- GSE269991 had 15 processed-like count-matrix files.
- GSE150821 had 1 processed spreadsheet.
- GSE329346 had 1 processed gene-expression file.
- GSE291412 had 1 gene-count CSV file.
- GSE284246 had 1 processed signal-intensity file.
- GSE324163 had 2 expression spreadsheet files.
- GSE225870 had 1 processed data CSV file.
- GSE132815 had 5 count files.

These results improve feasibility assessment because processed expression matrices are more suitable for a first reproducible PhD analysis than large raw sequencing files.

### 4.5 Risk and Limitation Profile

The risk assessment classified 17 records as high risk, 6 as medium risk, and 2 as low risk. The most common risk factors were:

- missing dose, duration, tissue, or control metadata
- small or unknown sample size
- processed data availability uncertainty
- missing publication links
- *Daphnia* annotation uncertainty
- unclear source-specific file structure for SRA or BioStudies records

This confirms that the framework should be used as a screening and prioritisation tool, not as a substitute for manual source-record review.

## 5. Discussion

### 5.1 Value of a Metadata-First Approach

The framework addresses a practical but important obstacle in predictive ecotoxicology: before modelling can begin, researchers need to identify which public datasets are real, relevant, traceable, and feasible to analyse. A metadata-first workflow reduces the risk of selecting datasets that later prove unusable because of missing controls, inaccessible processed files, unclear dose information, or poor biological relevance.

The current results show that public *Daphnia magna* transcriptomic datasets can support the early stages of Chapter 3 and Chapter 5. In particular, GSE245268 and GSE269991 are strong candidates because they directly address chemical exposure in *Daphnia*, include large sample counts, and indicate processed data availability. GSE131587 is also strategically important because it introduces single and combined pharmaceutical exposures, which may later support mixture-analysis discussion or an optional extension.

### 5.2 Relationship to Chapter 3

Chapter 3 aims to map chemical-induced transcriptomic responses across resolutions. The current dataset landscape supports three possible analysis tracks:

1. A *Daphnia*-first track using GSE245268, GSE269991, GSE156769, GSE131587, and related datasets.
2. A cross-resolution track using data-rich single-cell or spatial resources such as GSE139944 and GSE206294.
3. A cross-species or pathway-level track using mammalian, fish, or other model systems as reference resources.

The most conservative first step is to start with a processed *Daphnia* count matrix, perform standard differential expression or dose-response modelling, and then map results to pathways or response modules. Only after within-dataset analysis is stable should cross-resolution or cross-species comparisons be attempted.

### 5.3 Relationship to Chapter 4

Chapter 4 requires linking spatial molecular perturbations to tissue, organ, or organism-level phenotypic outcomes. Fully matched chemical exposure, spatial transcriptomics, and phenotype data may be rare. The current framework therefore identifies method-development analogues, including spatial transcriptomics resources and datasets with phenotype or behavioural anchors. GSE206294 is relevant because it combines TCDD exposure with single-nuclei RNA-seq and spatial transcriptomics in mouse liver. Although it is not *Daphnia*, it can support method development for spatial toxicogenomic interpretation.

### 5.4 Relationship to Chapter 5

Chapter 5 focuses on transferring knowledge to *Daphnia magna*. The current landscape identifies multiple *Daphnia* datasets with chemical exposure, transcriptomic data, and in several cases phenotype or apical endpoint context. These can support direct *Daphnia* interpretation, while data-rich systems can provide reference signatures, pathway information, or model-pretraining resources. However, gene-level transfer must be handled cautiously because *Daphnia* annotation remains less complete than annotation for human, mouse, or rat.

### 5.5 Biological Interpretation

The framework is designed to support biological interpretation rather than only computational prediction. Dataset selection is therefore based not only on sample size or data availability, but also on whether the dataset can connect exposure to transcriptomic response, pathway interpretation, phenotype, and adverse outcome relevance. The planned downstream analyses should prioritise:

- dose-response or treatment-control transcriptomic signatures
- pathway and GO enrichment
- toxicology-relevant response modules
- cell-type or tissue-region specificity where available
- phenotype anchoring when apical, behavioural, imaging, or histological data exist
- explicit uncertainty for AOP-related interpretation

## 6. Proposed First Analysis

Based on the current evidence, the recommended first analysis should focus on a *Daphnia magna* dataset with processed expression data and clear chemical exposure metadata.

The strongest candidates are:

1. GSE245268: PFAS transcriptomic points of departure in *Daphnia magna*.
2. GSE269991: chemical transcriptomic points of departure for Great Lakes contaminant prioritisation in *Daphnia magna*.
3. GSE156769: RNA-seq responses to ionic liquid exposure in *Daphnia magna*.
4. GSE131587: single and mixture neuroactive drug exposures in *Daphnia magna*.

A practical first workflow would be:

1. Manually open the GEO source record and confirm source metadata.
2. Confirm processed expression matrix availability and file size.
3. Download one small processed matrix only.
4. Build a sample metadata table with treatment, control, dose, duration, tissue, and replicate labels.
5. Run basic QC and normalisation.
6. Perform differential expression or dose-response modelling.
7. Summarise enriched pathways and toxicology-relevant response modules.
8. Record uncertainty before making any AOP or cross-species claims.

## 7. Limitations

This work has several limitations.

First, the current system uses metadata and source file listings. It does not yet parse every source-specific sample table in full detail. Manual confirmation is still required before biological analysis.

Second, processed data availability is easier to assess for GEO supplementary directories than for SRA, BioStudies, or ArrayExpress records. Future work should add source-specific file APIs and better parsing.

Third, chemical ontology mapping is heuristic. It is useful for screening but should later be connected to formal identifiers such as CAS, PubChem CID, ChEBI, or DSSTox where possible.

Fourth, current ranking is a decision-support score, not a biological truth. Datasets with high scores may still be unsuitable after manual review, while lower-ranked datasets may become valuable for a specific research question.

Fifth, *Daphnia magna* annotation remains a major uncertainty. Direct gene-level interpretation may be incomplete, and pathway-level or module-level interpretation may often be more robust.

Finally, this draft does not yet include a full literature review. General toxicology, ecotoxicology, NAM, AOP, and multimodal integration references must be added during thesis development.

## 8. Conclusion

This study presents a reproducible, metadata-first research-agent framework for identifying and prioritising public omics datasets relevant to predictive ecotoxicology and chemical risk assessment. The system supports the early stages of a Biosciences PhD thesis by linking dataset discovery to biological interpretation, evidence audit, safe data access, dataset ranking, thesis planning, and supervisor reporting. The current results identify multiple public *Daphnia magna* transcriptomic datasets suitable for Chapter 3 and Chapter 5 development, while also identifying spatial and single-cell resources that may support cross-resolution method development for Chapter 4. The framework provides a practical foundation for moving from public metadata discovery to a first reproducible chemical transcriptomics analysis.

## Dataset Source Records

The following source records are candidates used in the current dataset landscape. Each requires manual source-record confirmation before thesis-level conclusions.

- GSE131587: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131587; PMID 31517487
- GSE149738: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149738
- GSE156769: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE156769; PMID 33199138
- GSE245268: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE245268; PMID 38450772
- GSE269991: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE269991
- GSE117243: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE117243; PMID 31486145
- GSE122265: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE122265; PMID 30817885
- GSE150821: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE150821
- GSE206294: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE206294; PMID 36222588
- GSE13866: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE13866; PMID 19187980
- GSE13169: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE13169; PMID 21744839
- GSE139944: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE139944; PMID 31806696
- E-MTAB-798: https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-798
- 10x Genomics public datasets: https://www.10xgenomics.com/datasets

## Draft Figure Plan

**Figure 1. Framework overview.** Modular research-agent workflow from search terms and source APIs to inventory, curation, ranking, risk audit, and reports.

**Figure 2. Dataset landscape.** Heatmap showing candidate datasets by species, modality, chemical class, processed data availability, phenotype availability, and thesis chapter relevance.

**Figure 3. Daphnia candidate shortlist.** Comparison of top *Daphnia magna* datasets by exposure, sample size, processed data evidence, PMID availability, and recommended thesis use.

**Figure 4. Safe data access audit.** Source file audit showing processed-like files versus raw-like files across GEO supplementary directories.

**Figure 5. Chapter integration map.** Links between Chapter 3 transcriptomic perturbation signatures, Chapter 4 spatial or phenotype anchoring, and Chapter 5 *Daphnia* transfer.

## Notes for Revision

- Add formal literature references for NAMs, AOPs, toxicogenomics, omics integration, and *Daphnia magna* ecotoxicology.
- Manually verify top GEO source records and supplementary files.
- Decide whether the first biological analysis should use GSE245268, GSE269991, GSE156769, or GSE131587.
- Add a methods subsection once the first processed matrix has been downloaded and analysed.
- Replace "transcriptomics (unspecified)" with exact platform labels after source-record curation.
- Add a short Chinese summary if needed for internal notes, but keep the thesis-facing manuscript in English.

