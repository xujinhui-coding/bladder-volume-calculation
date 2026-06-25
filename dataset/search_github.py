import urllib.request
import json
import urllib.parse

def search_github(query):
    url = f'https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            print(f"--- GitHub Results for '{query}' ---")
            for repo in data.get('items', [])[:5]:
                print(f"Repo: {repo['name']} - {repo['html_url']}")
                print(f"Desc: {repo['description']}")
                print()
    except Exception as e:
        print("GitHub Error:", e)

search_github("bladder ultrasound")
search_github("bladder segmentation")
