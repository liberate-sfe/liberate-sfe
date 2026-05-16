# Dataset Shortlist & Recommendations for Chapter 3

Based on the initial search, here is a ranked shortlist of the most promising datasets to establish the foundation of Chapter 3.

## Top Recommendations (The 3-5 Best Datasets for Initial Analysis)

### 1. Open TG-GATEs (E-MTAB-798) & DrugMatrix (GSE57815)
* **Why it is useful:** These are the gold standards for toxicogenomics. They contain hundreds of chemicals tested in vivo (liver/kidney) with matched histopathology (phenotypes).
* **Biological Question:** Are there shared transcriptomic signatures across different classes of toxicants, and how do they link to adverse phenotypic outcomes (AOPs)?
* **Resolution:** Bulk Microarray
* **Matched Controls:** Yes
* **Phenotype Information:** Yes (Rich pathology and clinical chemistry data)
* **Limitations:** Older technology (microarray), limited to rat/human models, no spatial/single-cell resolution.

### 2. GSE139944: Massively Multiplex Chemical Transcriptomics (sci-RNA-seq)
* **Why it is useful:** This dataset represents a state-of-the-art approach to high-throughput single-cell toxicogenomics. It covers multiple cell lines exposed to various small molecule inhibitors.
* **Biological Question:** How do transcriptomic responses to chemical exposures vary across different cell types and subpopulations? Can we identify cell-type-specific vulnerability?
* **Resolution:** Single-cell RNA-seq (sci-RNA-seq)
* **Matched Controls:** Yes
* **Phenotype Information:** No direct organismal phenotype (in vitro only)
* **Limitations:** Focuses on human cancer cell lines rather than ecological models; in vitro only.

### 3. TCDD Cross-Species Case Study (GSE42084 Zebrafish + GSE10082 Rat + GSE206294 Spatial)
* **Why it is useful:** TCDD (Dioxin) is a well-studied environmental toxicant with highly conserved AHR-mediated signaling. Combining these datasets allows a multi-resolution, cross-species analysis.
* **Biological Question:** Can we track a highly specific chemical perturbation signature (TCDD/AHR) from bulk mammalian tissue, to bulk ecological models (Zebrafish), down to spatial transcriptomic resolution?
* **Resolution:** Bulk and Spatial Transcriptomics
* **Matched Controls:** Yes
* **Phenotype Information:** Developmental phenotypes in Zebrafish.
* **Limitations:** Disparate studies mean heavy batch effects; spatial data (GSE206294) has a limited targeted gene panel.

### 4. GSE45605: Daphnia magna Environmental Exposure
* **Why it is useful:** Directly incorporates your final focal ecotoxicological model (*Daphnia magna*) exposed to environmental stressors (effluents).
* **Biological Question:** What is the baseline transcriptomic response of *Daphnia magna* to complex environmental stressors, and how does it map to reproduction/survival phenotypes?
* **Resolution:** Bulk Microarray
* **Matched Controls:** Yes
* **Phenotype Information:** Yes (Reproduction and survival)
* **Limitations:** Uses complex mixtures (effluents) rather than single, pure chemicals, making specific chemical signature derivation difficult.

## Summary of Approach

For the **first analysis**, I recommend starting with:
1. **Open TG-GATEs / DrugMatrix** to establish robust bulk signatures and Adverse Outcome Pathway (AOP) linkages.
2. **GSE139944** to explore how these chemical signatures resolve at the single-cell level.
3. The **TCDD Cross-Species Case Study** to build the computational methodology for translating mammalian/data-rich signatures to ecotoxicological models (Zebrafish, serving as a bridge to Daphnia).
