import urllib.request
import json
import urllib.parse
import base64

def fetch_repo_readme(repo_full_name):
    url = f'https://api.github.com/repos/{repo_full_name}/readme'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            content = base64.b64decode(data['content']).decode('utf-8', errors='ignore')
            return content
    except:
        return ''

def fetch_paper_info(doi_or_title):
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(doi_or_title)}&fields=title,authors,year,venue,url,abstract,citationCount"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            papers = data.get('data', [])
            if papers:
                p = papers[0]
                return f"[{p.get('citationCount', 0)} citations] {p.get('title')} ({p.get('year')}) - {p.get('venue')}\nURL: {p.get('url')}"
    except:
        return "Could not fetch paper from Semantic Scholar"

queries = ['bladder ultrasound active contour', 'bladder ultrasound DRLSE', 'bladder segmentation level set github']
for q in queries:
    url = f'https://api.github.com/search/repositories?q={urllib.parse.quote(q)}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            for repo in data.get('items', [])[:2]:
                print(f"Repo: {repo['full_name']} - {repo['html_url']}")
                print(f"Description: {repo['description']}")
                readme = fetch_repo_readme(repo['full_name'])
                print(f"README Snippet: {readme[:400].replace(chr(10), ' ')}")
                print("-" * 50)
    except Exception as e:
        pass
