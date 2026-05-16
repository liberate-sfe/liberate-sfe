# Biosciences Omics Agent Project Instructions

This repository supports a Biosciences PhD project on omics and phenotypic data integration for predictive ecotoxicology and chemical risk assessment.

Scientific priority:
The project should support biological interpretation, not only machine learning. Always connect computational outputs back to chemical exposure, transcriptomic perturbation, pathway response, tissue/cell-type response, phenotype, adverse outcome relevance, and Daphnia magna transfer.

Data integrity rules:
- Never fabricate dataset accessions.
- Every dataset must have a source link.
- Clearly distinguish confirmed metadata from inferred metadata.
- If dose, duration, tissue, or control information is missing, mark it as missing.
- Do not download large raw sequencing files unless explicitly approved.
- Prefer processed data and metadata first.
- Respect repository terms of use, rate limits, and robots.txt.

Coding rules:
- Use clear modular Python code.
- Use docstrings and type hints where useful.
- Write outputs to predictable folders.
- Keep workflow steps reproducible.
- Log important decisions.
- Include small tests where possible.
- Do not hard-code my local paths.
- Use config files for search terms, source lists, and workflow settings.

Research workflow:
1. Discover datasets.
2. Build inventory.
3. Curate metadata.
4. Rank datasets.
5. Download small processed data examples.
6. Prepare analysis templates.
7. Generate supervisor-friendly reports.

The first priority is Chapter 3:
Mapping Chemical-Induced Transcriptomic Responses Across Resolutions.

Do not attempt to write the full thesis chapter. Focus on building tools that help identify and analyse real public omics datasets.

## Agent Responsibilities

| Agent | Role |
| --- | --- |
| OrchestratorAgent | Coordinates workflow, config, logging, outputs, and large-download guardrails. |
| DatasetDiscoveryAgent | Searches public metadata sources and writes traceable dataset inventories. |
| DaphniaDataHarvesterAgent | Searches and prioritises Daphnia magna public omics records. |
| DataAccessAgent | Prepares safe processed/raw data manifests without large automatic downloads. |
| MetadataCurationAgent | Harmonises species, modality, dose/duration placeholders, controls, and missing metadata flags. |
| ChemicalOntologyAgent | Standardises chemical names and synonyms such as PFAS, PFOA, cadmium, and pesticide classes. |
| EvidenceAuditAgent | Checks accessions, source links, paper fields, and missing metadata. |
| DatasetRankingAgent | Ranks datasets for Chapter 3 feasibility and Daphnia transfer relevance. |
| SupervisorReportAgent | Writes a concise weekly update for Albert / Luisa. |
| FigurePlanningAgent | Suggests Chapter 3 figures based on metadata, modality, and analysis readiness. |
| ThesisLinkingAgent | Links datasets and planned analyses to thesis aims and research questions. |
| RiskAndLimitationAgent | Lists risks such as missing metadata, small sample size, weak source evidence, and Daphnia annotation uncertainty. |
| OmicsPreprocessingAgent | Creates small preprocessing examples and QC templates. |
| DifferentialExpressionAgent | Provides bulk, microarray, single-cell, and spatial DE templates. |
| PathwayInterpretationAgent | Supports GO/KEGG/Reactome/toxicology interpretation without fabricating AOP links. |
| CrossSpeciesMappingAgent | Plans conservative transfer from data-rich organisms to Daphnia magna. |
| ReportWriterAgent | Writes broader Chapter 3 review and analysis planning reports. |
| ReproducibilityAndQAAgent | Checks schema, traceability, tests, logs, and reproducibility files. |

Future extensions can add richer result-aware behaviour once differential-expression and pathway tables exist.
