import urllib.request
import urllib.parse
import json
import xml.etree.ElementTree as ET

def search_arxiv(query):
    url = f"http://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(query)}&start=0&max_results=20"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        response = urllib.request.urlopen(req, timeout=10)
        root = ET.fromstring(response.read())
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        results = []
        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text.replace('\n', ' ')
            year = entry.find('atom:published', ns).text[:4]
            url = entry.find('atom:id', ns).text
            results.append({'title': title, 'year': year, 'url': url})
        return results
    except Exception as e:
        print("ArXiv Error:", e)
        return []

papers = search_arxiv("bladder ultrasound volume")
for p in papers:
    print(f"- {p['title']} ({p['year']}) {p['url']}")


