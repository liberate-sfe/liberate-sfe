import os
import pandas as pd
import numpy as np
from scipy import stats
import GEOparse
import gseapy as gp
import matplotlib.pyplot as plt

def generate_outcome():
    print("1. Loading dataset GSE42084...")
    filepath = "./data/GSE42084_family.soft.gz"
    if not os.path.exists(filepath):
        print("Dataset not found. Run 02_download_metadata.py first.")
        return
        
    gse = GEOparse.get_GEO(filepath=filepath)
    
    print("2. Extracting expression matrix and metadata...")
    expr_matrix = pd.DataFrame()
    metadata = {}
    
    for gsm_name, gsm in gse.gsms.items():
        if not gsm.table.empty:
            tmp = gsm.table.set_index('ID_REF')[['VALUE']]
            tmp.columns = [gsm_name]
            if expr_matrix.empty:
                expr_matrix = tmp
            else:
                expr_matrix = expr_matrix.join(tmp, how='outer')
                
        # Extract treatment (TCDD vs DMSO/Control) from title
        titles = gsm.metadata.get('title', [])
        treatment = "Control"
        for t in titles:
            if "TCDD" in t and "E2" not in t:
                treatment = "TCDD"
            elif "DMSO" in t:
                treatment = "Control"
            elif "E2" in t:
                treatment = "E2"
        metadata[gsm_name] = {'treatment': treatment}
        
    meta_df = pd.DataFrame.from_dict(metadata, orient='index')
    print(f"   Found {len(meta_df[meta_df['treatment'] == 'TCDD'])} TCDD samples and {len(meta_df[meta_df['treatment'] == 'Control'])} Control samples.")

    print("3. Performing simple Differential Expression (TCDD vs Control)...")
    # Separate matrices
    tcdd_cols = meta_df[meta_df['treatment'] == 'TCDD'].index.tolist()
    ctrl_cols = meta_df[meta_df['treatment'] == 'Control'].index.tolist()
    
    if len(tcdd_cols) == 0 or len(ctrl_cols) == 0:
        print("   Could not identify TCDD and Control groups automatically. Please check metadata.")
        # Let's inspect characteristics if failed
        print(meta_df.head())
        return

    # Basic t-test and logFC
    # Note: Microarray data is usually already log2 transformed.
    results = []
    for gene in expr_matrix.index:
        tcdd_vals = expr_matrix.loc[gene, tcdd_cols].dropna().values
        ctrl_vals = expr_matrix.loc[gene, ctrl_cols].dropna().values
        
        if len(tcdd_vals) > 2 and len(ctrl_vals) > 2:
            fc = np.mean(tcdd_vals) - np.mean(ctrl_vals) # Assuming already log2
            t_stat, p_val = stats.ttest_ind(tcdd_vals, ctrl_vals)
            results.append({'Gene': gene, 'log2FC': fc, 'p_value': p_val})
            
    res_df = pd.DataFrame(results).dropna()
    # Simple FDR (Benjamini-Hochberg) - simplified
    res_df['FDR'] = res_df['p_value'] * len(res_df) / res_df['p_value'].rank()
    res_df.loc[res_df['FDR'] > 1, 'FDR'] = 1
    
    # Needs to map probe IDs to gene symbols for pathway enrichment. 
    # For a quick demo, we will use the probe ID if no mapping, but it might fail gseapy.
    # Let's see if we can get Gene Symbols from GPL
    gpl = gse.gpls[list(gse.gpls.keys())[0]]
    if 'Gene Symbol' in gpl.table.columns:
        mapping = gpl.table.set_index('ID')['Gene Symbol'].to_dict()
    elif 'GENE_SYMBOL' in gpl.table.columns:
         mapping = gpl.table.set_index('ID')['GENE_SYMBOL'].to_dict()
    else:
        # Fallback to whatever column might look like gene symbol
        # Let's just grab the first column that isn't ID
        mapping = gpl.table.set_index('ID')[gpl.table.columns[1]].to_dict()

    res_df['Gene_Symbol'] = res_df['Gene'].map(mapping)
    res_df['Gene_Symbol'] = res_df['Gene_Symbol'].apply(lambda x: str(x).split('///')[0].strip() if pd.notnull(x) else None)
    sig_genes = res_df[(res_df['p_value'] < 0.05) & (res_df['log2FC'].abs() > 0.5)]
    print(f"   Found {len(sig_genes)} significant differentially expressed genes.")
    
    sig_genes.to_csv("GSE42084_TCDD_vs_Control_DEGs.csv", index=False)
    print("   Saved DEGs to GSE42084_TCDD_vs_Control_DEGs.csv")
    
    print("4. Running Pathway Enrichment (GO Biological Process)...")
    gene_list = sig_genes['Gene_Symbol'].dropna().unique().tolist()
    gene_list = [g for g in gene_list if g and g != 'nan']
    
    if len(gene_list) > 0:
        # Zebrafish pathways in gseapy might be limited. Let's try general KEGG/GO or Zebrafish specific if available.
        # Enrichr supports Zebrafish via specific libraries, but we can try human ortholog mapping or basic GO.
        try:
            enr = gp.enrichr(gene_list=gene_list,
                             gene_sets=['GO_Biological_Process_2023'],
                             organism='zebrafish', # if enrichr supports it, else default to human for demo
                             outdir=None)
            res = enr.results
            top_pathways = res[res['P-value'] < 0.05].head(5)
            print("\nTop 5 Enriched Pathways:")
            print(top_pathways[['Term', 'Overlap', 'Adjusted P-value']])
        except Exception as e:
            print(f"Enrichment failed: {e}")
            print("Try mapping to human orthologs for better enrichment results in the actual pipeline.")
    else:
        print("No valid gene symbols found for enrichment.")
        
    print("\nOutcome generated successfully!")

if __name__ == "__main__":
    generate_outcome()
