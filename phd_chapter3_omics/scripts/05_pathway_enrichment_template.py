import pandas as pd
import gseapy as gp

def run_pathway_enrichment(deg_df, gene_col, logfc_col, pval_col, p_threshold=0.05, species='Human'):
    """
    Runs pathway enrichment on a set of significantly differentially expressed genes.
    Uses gseapy (Gene Set Enrichment Analysis in Python).
    """
    # Filter for significant genes
    sig_genes = deg_df[deg_df[pval_col] < p_threshold]
    gene_list = sig_genes[gene_col].tolist()
    
    print(f"Running enrichment for {len(gene_list)} significant genes...")
    
    # Choose gene sets based on species (e.g., KEGG, GO_Biological_Process)
    gene_sets = ['GO_Biological_Process_2023', 'KEGG_2021_Human'] 
    if species.lower() == 'mouse':
        gene_sets = ['GO_Biological_Process_2023', 'KEGG_2019_Mouse']
    
    # Run Enrichr
    enr = gp.enrichr(gene_list=gene_list,
                     gene_sets=gene_sets,
                     organism=species,
                     outdir=None) # Set outdir to save plots automatically
                     
    return enr.results

def run_gsea(rnk_df, species='Human'):
    """
    Runs Pre-ranked GSEA. 
    rnk_df should have two columns: [Gene_Name, Ranking_Metric (e.g., log2FC)]
    """
    print("Running Pre-ranked GSEA...")
    gene_sets = 'KEGG_2021_Human'
    
    pre_res = gp.prerank(rnk=rnk_df,
                         gene_sets=gene_sets,
                         threads=4,
                         min_size=5,
                         max_size=1000,
                         permutation_num=1000,
                         outdir=None,
                         seed=6,
                         verbose=True)
    return pre_res.res2d

if __name__ == "__main__":
    print("Pathway enrichment template ready. Ensure 'gseapy' is installed.")
