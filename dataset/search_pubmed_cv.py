import urllib.request
import urllib.parse
import json

def search_pubmed_cv():
    term = '("Urinary Bladder"[Mesh] OR bladder) AND ("Ultrasonography"[Mesh] OR ultrasound) AND ("edge detection" OR "active contour" OR "level set" OR "region growing" OR "watershed" OR "morphological" OR "snake algorithm" OR "computer vision" OR "traditional algorithm") NOT ("Deep Learning"[Mesh] OR "Machine Learning"[Mesh] OR "neural network" OR "deep learning" OR "CNN" OR "U-Net")'
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={urllib.parse.quote(term)}&retmode=json&retmax=20"
    
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            ids = data.get('esearchresult', {}).get('idlist', [])
            
            if not ids:
                print("PubMed: No results found.")
                return
                
            # Fetch details
            summary_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={','.join(ids)}&retmode=json"
            req2 = urllib.request.Request(summary_url)
            with urllib.request.urlopen(req2) as response2:
                summary_data = json.loads(response2.read().decode())
                
                print("--- PubMed CV Results ---")
                for uid in ids:
                    doc = summary_data.get('result', {}).get(uid, {})
                    title = doc.get('title', '')
                    pubdate = doc.get('pubdate', '')[:4]
                    journal = doc.get('fulljournalname', '')
                    print(f"[{pubdate}] {title}")
                    print(f"   Venue: {journal} | PMID: {uid}")
                    print(f"   URL: https://pubmed.ncbi.nlm.nih.gov/{uid}/")
                    print()
    except Exception as e:
        print("PubMed Error:", e)

if __name__ == "__main__":
    search_pubmed_cv()
