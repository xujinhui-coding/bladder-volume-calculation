import urllib.request
import urllib.parse
import json

def search_semantic_scholar_cv_broad():
    # Searching for traditional CV edge detection / segmentation methods for bladder ultrasound
    query = "bladder ultrasound segmentation active contour level set edge detection"
    
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&fields=title,authors,year,venue,citationCount,externalIds,url,abstract&limit=30"
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            papers = data.get('data', [])
            
            # Filter out obvious deep learning papers
            dl_keywords = ['deep learning', 'neural network', 'cnn', 'u-net', 'unet', 'deep-learning']
            cv_papers = []
            
            for p in papers:
                title_abstract = ((p.get('title') or '') + " " + (p.get('abstract') or '')).lower()
                if any(kw in title_abstract for kw in dl_keywords):
                    continue
                cv_papers.append(p)
                
            cv_papers.sort(key=lambda x: x.get('citationCount') or 0, reverse=True)
            
            print(f"--- Semantic Scholar Traditional CV Results ---")
            for p in cv_papers[:8]:
                print(f"[{p.get('citationCount') or 0} citations] ({p.get('year')}) {p.get('title')}")
                print(f"   Venue: {p.get('venue')}")
                print(f"   URL: {p.get('url')}")
                print()
                
    except Exception as e:
        print(f"Semantic Scholar API error: {e}")

if __name__ == "__main__":
    search_semantic_scholar_cv_broad()
