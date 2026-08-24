import urllib.request
import json

url = "https://api.github.com/repos/rhasspy/piper/releases"
with urllib.request.urlopen(url) as response:
    data = json.load(response)

for rel in data[:5]:
    print(f'Release: {rel["tag_name"]}')
    pt_assets = [a for a in rel["assets"] if "pt" in a["name"].lower() or "br" in a["name"].lower()]
    for asset in pt_assets[:10]:
        print(f'  {asset["name"]} -> {asset["browser_download_url"]}')
    if not pt_assets:
        print("  (sem vozes pt/br)")
    print("...")