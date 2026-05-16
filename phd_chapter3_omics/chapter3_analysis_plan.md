# Chapter 3 Analysis Plan: Mapping Chemical-Induced Transcriptomic Responses Across Resolutions

This plan outlines the computational framework for integrating multi-resolution omics data to support predictive ecotoxicology, focusing on chemical perturbation signatures.

## User Review Required
> [!IMPORTANT]
> Please review the dataset selection criteria and the 3-5 recommended datasets in the dataset shortlist. Let me know if you approve of focusing on the DrugMatrix/Open TG-GATEs (for bulk AOP linkages), GSE139944 (for single-cell), and a cross-species TCDD case study as the initial analysis.

## Open Questions
> [!NOTE]
> 1. Do you prefer R (Bioconductor) or Python (Scanpy/PyDESeq2) for the primary analysis pipeline? Starter scripts have been provided in Python, but can be easily adapted to R.
> 2. For cross-species mapping to Daphnia magna, do you already have a preferred orthology database (e.g., OrthoDB, Ensembl Compara) or should we rely on pathway-level conservation (e.g., Reactome)?

## Proposed Changes
### Project Structure
- `data_inventory.csv`: A comprehensive list of 10 candidate datasets.
- `dataset_shortlist.md`: Detailed breakdown and ranking of the most promising datasets.
- `scripts/`: Starter scripts for downloading and analyzing the data.

### Analysis Workflow
1. **Candidate Research Questions**
   - How do specific chemicals (e.g., TCDD) perturb gene expression across bulk, single-cell, and spatial resolutions?
   - Can we identify conserved transcriptomic signatures between data-rich mammalian models and ecotoxicological models like *Daphnia magna* and Zebrafish?
   - How effectively do these signatures map to Adverse Outcome Pathway (AOP) Key Events?

2. **Dataset Selection Criteria**
   - Must have a known chemical stressor.
   - Must include appropriate control samples.
   - For bulk data: preference for matched phenotypic data (e.g., Open TG-GATEs).
   - For single-cell/spatial: preference for clear cellular resolution of drug/chemical response.

3. **Preprocessing and Quality Control**
   - **Bulk:** Normalization (RMA for microarrays, TPM/DESeq2 for RNA-seq), batch effect correction (ComBat).
   - **Single-cell:** Filtering (mitochondrial content, total counts), normalization (Scran or LogNormalize), highly variable gene selection, integration (Harmony or scVI).
   - **Spatial:** Spatial coordinate alignment, spot-level QC, cell-type deconvolution.

4. **Differential Expression Analysis**
   - **Bulk:** DESeq2 or Limma (depending on data type).
   - **Single-cell:** Pseudo-bulk aggregation followed by DESeq2/Limma, or Wilcoxon rank-sum for cell-type specific markers.

5. **Pathway / GO / AOP Interpretation**
   - Gene Set Enrichment Analysis (GSEA) using GO Biological Processes and Reactome.
   - Mapping differentially expressed genes to ToxCast/Tox21 targets and AOP-Wiki events.

6. **Cross-Dataset and Cross-Species Harmonization**
   - Harmonize gene names to human/mouse Ensembl IDs using orthology mapping (e.g., biomaRt).
   - Use pathway-level scoring (e.g., PROGENy, GSVA) to compare responses across species where direct 1:1 orthologs are missing.

7. **Visualizations**
   - UMAP/t-SNE for single-cell clustering.
   - Volcano plots and heatmaps for DEGs.
   - Spatial transcriptomics overlay plots showing chemical response signatures.
   - Cross-species correlation matrices of pathway enrichment scores.

8. **Risks and Limitations**
   - *Batch Effects:* Highly prevalent when integrating public data from different labs.
   - *Species Divergence:* Mapping specific gene responses to *Daphnia magna* might be difficult due to lack of 1:1 orthologs; pathway-level mapping mitigates this.
   - *Resolution Mismatch:* Comparing bulk microarray to sci-RNA-seq involves different sensitivities and noise profiles.
