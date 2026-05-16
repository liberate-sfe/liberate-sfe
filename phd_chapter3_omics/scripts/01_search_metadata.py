import pandas as pd
import requests
import json
import argparse

def fetch_geo_metadata(accession):
    """
    Fetches basic metadata for a given GEO accession using the E-utilities API.
    Note: For a full structured metadata fetch, the GEOparse library is recommended.
    """
    print(f"Fetching metadata for {accession}...")
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gds&term={accession}[Accession]&retmode=json"
    
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        id_list = data.get('esearchresult', {}).get('idlist', [])
        
        if id_list:
            summary_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gds&id={','.join(id_list)}&retmode=json"
            summary_resp = requests.get(summary_url)
            if summary_resp.status_code == 200:
                summary_data = summary_resp.json()
                return summary_data.get('result', {})
    
    return {"error": "Could not fetch metadata"}

if __name__ == "__main__":
    # Example: Read from the data inventory
    # df = pd.read_csv('../data_inventory.csv')
    # accessions = df['accession'].dropna().tolist()
    
    example_accession = "GSE139944"
    metadata = fetch_geo_metadata(example_accession)
    
    # Save metadata to JSON
    with open(f"{example_accession}_metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)
        
    print(f"Saved metadata for {example_accession}. Check {example_accession}_metadata.json")
