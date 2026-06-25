import urllib.request
import json
import base64

def get_repo_info(repo_full_name):
    url = f'https://api.github.com/repos/{repo_full_name}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = json.loads(urllib.request.urlopen(req).read().decode())
    
    readme_url = f'https://api.github.com/repos/{repo_full_name}/readme'
    readme = ''
    try:
        readme_data = json.loads(urllib.request.urlopen(urllib.request.Request(readme_url, headers={'User-Agent': 'Mozilla/5.0'})).read().decode())
        readme = base64.b64decode(readme_data['content']).decode('utf-8')
    except:
        pass
    
    return data, readme

def list_root_files(repo_full_name):
    url = f'https://api.github.com/repos/{repo_full_name}/contents'
    try:
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})).read().decode())
        return [f['name'] for f in data]
    except:
        return []

# Jaclyn922
data, readme = get_repo_info('Jaclyn922/Enhancing-Pelvic-View-Bladder-Ultrasound-Image')
print('=== Jaclyn922/Enhancing-Pelvic-View-Bladder-Ultrasound-Image ===')
print('Desc:', data['description'])
print('Stars:', data['stargazers_count'])
print('Files:', list_root_files('Jaclyn922/Enhancing-Pelvic-View-Bladder-Ultrasound-Image'))
print()
if readme:
    print('---README snippet---')
    print(readme[:1500])
print()

# allanwillms/volcalc files
print('=== volcalc files ===')
print(list_root_files('allanwillms/volcalc'))
print()

# More repos
more_repos = ['MayankKr10/Vision-A1', 'Rishabh-S1899/Detection-with-Prompting', 'gbc-iitd/US_UCL']
for repo_name in more_repos:
    try:
        data, readme = get_repo_info(repo_name)
        print(f'=== {repo_name} ===')
        print('Desc:', data.get('description'))
        print('URL:', data['html_url'])
        print('Files:', list_root_files(repo_name)[:10])
        if readme:
            print('---README snippet---')
            print(readme[:800])
        print()
    except Exception as e:
        print(f'{repo_name}: error {e}')
