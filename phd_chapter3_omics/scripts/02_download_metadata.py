import GEOparse
import os

def download_geo_data(accession, download_dir="./data"):
    """
    Downloads the SOFT file for a given GEO accession.
    This contains the metadata and processed data matrix.
    DOES NOT download raw sequencing files (FASTQ/CEL) to save space, 
    as per Chapter 3 constraints.
    """
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)
        
    print(f"Initiating download for {accession} SOFT file (processed data and metadata)...")
    try:
        # destdir specifies where to save the .soft.gz file
        gse = GEOparse.get_GEO(geo=accession, destdir=download_dir)
        print(f"Successfully downloaded {accession}.")
        print(f"Number of samples: {len(gse.gsms)}")
        print(f"Platform: {list(gse.gpls.keys())}")
        return gse
    except Exception as e:
        print(f"Error downloading {accession}: {e}")
        return None

if __name__ == "__main__":
    # Ensure you only run this on datasets you are ready to analyze!
    # Example: Download a smaller microarray dataset first
    target_dataset = "GSE42084" # Zebrafish TCDD
    download_geo_data(target_dataset)
