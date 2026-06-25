import urllib.request
import json
import urllib.parse
import base64

def search_arxiv():
    query = 'all:"bladder" AND all:"ultrasound" AND (all:"active contour" OR all:"level set" OR all:"watershed" OR all:"edge detection")'
    url = f"http://export.arxiv.org/api/query?search_query={urllib.parse.quote(query)}&start=0&max_results=5&sortBy=submittedDate&sortOrder=desc"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.read().decode())
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            print("--- ArXiv CV Results ---")
            for entry in root.findall('atom:entry', ns):
                title = entry.find('atom:title', ns).text.replace('\n', ' ')
                year = entry.find('atom:published', ns).text[:4]
                url_link = entry.find('atom:id', ns).text
                summary = entry.find('atom:summary', ns).text.replace('\n', ' ')
                
                print(f"[{year}] {title}")
                print(f"   URL: {url_link}")
                print(f"   Abstract snippet: {summary[:100]}...")
                print()
    except Exception as e:
        print("ArXiv Error:", e)

search_arxiv()
