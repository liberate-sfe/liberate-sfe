import pandas as pd
import GEOparse

def extract_expression_matrix(gse_object):
    """
    Extracts the expression matrix from a downloaded GEOparse object.
    Returns a pandas DataFrame where rows are genes/probes and columns are samples.
    """
    print(f"Extracting expression matrix for {gse_object.name}...")
    
    # Create an empty DataFrame
    expr_matrix = pd.DataFrame()
    
    # Iterate through samples and build the matrix
    for gsm_name, gsm in gse_object.gsms.items():
        if not gsm.table.empty:
            # Assuming 'ID_REF' is the probe/gene identifier and 'VALUE' is the expression
            tmp = gsm.table.set_index('ID_REF')[['VALUE']]
            tmp.columns = [gsm_name]
            
            if expr_matrix.empty:
                expr_matrix = tmp
            else:
                expr_matrix = expr_matrix.join(tmp, how='outer')
                
    return expr_matrix

def extract_sample_metadata(gse_object):
    """
    Extracts sample metadata (phenotypes, treatments, etc.) into a DataFrame.
    """
    metadata = {}
    for gsm_name, gsm in gse_object.gsms.items():
        # Flatten the metadata dictionary slightly for easier DataFrame conversion
        sample_meta = {}
        for key, value in gsm.metadata.items():
            sample_meta[key] = "; ".join(value) if isinstance(value, list) else value
        metadata[gsm_name] = sample_meta
        
    return pd.DataFrame.from_dict(metadata, orient='index')

if __name__ == "__main__":
    # Example usage assuming 02_download_metadata.py was run
    # gse = GEOparse.get_GEO(filepath="./data/GSE42084_family.soft.gz")
    # expr = extract_expression_matrix(gse)
    # meta = extract_sample_metadata(gse)
    # expr.to_csv("GSE42084_expression_matrix.csv")
    # meta.to_csv("GSE42084_sample_metadata.csv")
    print("Template for preparing expression matrix.")
