import urllib.request
import json

def fetch():
    url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pmc&id=13124574,13113953,13100105,13084665,13035649,12957618&retmode=json'
    try:
        data = json.loads(urllib.request.urlopen(url).read().decode())
        for uid in data['result']['uids']:
            title = data['result'][uid]['title']
            print(f"PMCID: {uid} | {title}")
    except Exception as e:
        print(e)
fetch()
