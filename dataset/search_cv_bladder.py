import urllib.request
import urllib.parse
import json

def search_semantic_scholar_cv():
    # Searching for traditional CV edge detection / segmentation methods for bladder ultrasound
    # "bladder ultrasound" + ("edge detection" | "active contour" | "level set" | "watershed" | "morphological")
    query = "bladder ultrasound segmentation edge detection active contour"
    
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&fields=title,authors,year,venue,citationCount,externalIds,url,abstract&limit=50"
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            papers = data.get('data', [])
            
            # Filter out obvious deep learning papers
            dl_keywords = ['deep learning', 'neural network', 'cnn', 'u-net', 'unet', 'deep-learning', 'deep neural']
            cv_papers = []
            
            for p in papers:
                title_abstract = ((p.get('title') or '') + " " + (p.get('abstract') or '')).lower()
                
                # Exclude if strongly focused on DL
                if any(kw in title_abstract for kw in dl_keywords):
                    continue
                    
                cv_papers.append(p)
                
            cv_papers.sort(key=lambda x: x.get('citationCount') or 0, reverse=True)
            
            print(f"--- Semantic Scholar CV Results (Total found: {len(cv_papers)} after filtering out DL) ---")
            for p in cv_papers[:10]:
                print(f"[{p.get('citationCount') or 0} citations] ({p.get('year')}) {p.get('title')}")
                print(f"   Venue: {p.get('venue')}")
                print(f"   URL: {p.get('url')}")
                print()
                
    except Exception as e:
        print(f"Semantic Scholar API error: {e}")

def search_github_cv():
    # Looking for traditional implementations, like OpenCV or MATLAB
    queries = [
        "bladder ultrasound opencv",
        "bladder ultrasound active contour",
        "bladder segmentation edge"
    ]
    
    print("--- GitHub Traditional CV Results ---")
    for q in queries:
        url = f'https://api.github.com/search/repositories?q={urllib.parse.quote(q)}&sort=stars'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                for repo in data.get('items', [])[:3]:
                    print(f"Repo: {repo['name']} - {repo['html_url']}")
                    print(f"Desc: {repo['description']}")
                    print(f"Query matched: {q}\n")
        except Exception as e:
            print("GitHub Error:", e)

if __name__ == "__main__":
    search_semantic_scholar_cv()
    search_github_cv()
