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

queries = [
    'bladder ultrasound "level set"',
    'bladder ultrasound "active contour"',
    'bladder volume "level set"',
    'bladder volume "active contour"'
]
for q in queries:
    url = f'https://api.github.com/search/repositories?q={urllib.parse.quote(q)}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            for repo in data.get('items', [])[:2]:
                print(f"Repo: {repo['full_name']} - {repo['html_url']}")
                print(f"Desc: {repo['description']}")
                readme = fetch_repo_readme(repo['full_name'])
                print(f"README Snippet: {readme[:300].replace(chr(10), ' ')}")
                print("-" * 50)
    except Exception as e:
        print("Error for", q, e)
