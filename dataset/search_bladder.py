import urllib.request
import urllib.parse
import json
import xml.etree.ElementTree as ET

def search_pubmed():
    term = '("Urinary Bladder"[Mesh] OR bladder) AND ("Ultrasonography"[Mesh] OR ultrasound) AND (volume OR "Organ Size"[Mesh]) AND ("Deep Learning"[Mesh] OR "Machine Learning"[Mesh] OR "Algorithms"[Mesh] OR segmentation OR "open source" OR github OR code) AND (2023:2026[pdat])'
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
                
                print("--- PubMed Results ---")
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

def search_arxiv():
    query = 'all:"bladder" AND all:"ultrasound" AND (all:"volume" OR all:"segmentation")'
    url = f"http://export.arxiv.org/api/query?search_query={urllib.parse.quote(query)}&start=0&max_results=20&sortBy=submittedDate&sortOrder=desc"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            root = ET.fromstring(response.read().decode())
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            print("--- ArXiv Results ---")
            for entry in root.findall('atom:entry', ns):
                title = entry.find('atom:title', ns).text.replace('\n', ' ')
                year = entry.find('atom:published', ns).text[:4]
                url_link = entry.find('atom:id', ns).text
                summary = entry.find('atom:summary', ns).text.replace('\n', ' ')
                
                # Filter by year 2023-2026
                if int(year) >= 2023:
                    print(f"[{year}] {title}")
                    print(f"   URL: {url_link}")
                    print(f"   Abstract snippet: {summary[:100]}...")
                    print()
    except Exception as e:
        print("ArXiv Error:", e)

if __name__ == "__main__":
    search_pubmed()
    search_arxiv()
