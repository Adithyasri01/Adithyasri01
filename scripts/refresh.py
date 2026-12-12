import json, os, pathlib, urllib.request, html, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
OWNER='Adithyasri01'
def get(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-dashboard'}
    if os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=30) as r: return json.load(r)
def render(values,subtitle):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 160" role="img"><title>Public GitHub metrics</title><rect width="800" height="160" rx="12" fill="#0b203b"/>']
    for i,(label,value) in enumerate(values):
        x=25+i*195
        out.append(f'<text x="{x}" y="45" fill="#b9d8ed" font-size="14" font-family="sans-serif">{html.escape(label)}</text><text x="{x}" y="90" fill="#67c8f4" font-size="34" font-family="sans-serif" font-weight="bold">{html.escape(str(value))}</text>')
    out.append(f'<text x="25" y="135" fill="#b9d8ed" font-size="13" font-family="sans-serif">{html.escape(subtitle)}</text></svg>')
    return ''.join(out)
def main():
    repos=[]
    for page in range(1,101):
        batch=get(f'/users/{OWNER}/repos?type=owner&per_page=100&page={page}')
        repos.extend(r for r in batch if not r['private'] and r['owner']['login'].lower()==OWNER.lower())
        if len(batch)<100: break
    else: raise RuntimeError('Pagination limit reached')
    projects=[r for r in repos if r['name'].lower()!=OWNER.lower()]
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d UTC')
    vals=[('Public projects',len(projects)),('Stars',sum(r['stargazers_count'] for r in projects)),('Forks',sum(r['forks_count'] for r in projects)),('Primary languages',len({r['language'] for r in projects if r['language']}))]
    rows=['| Public repository | Primary language | Stars | Forks |','|---|---|---:|---:|']
    for r in sorted(projects,key=lambda r:r['name'].lower()):
        rows.append(f"| [{r['name']}]({r['html_url']}) | {r['language'] or 'Not classified'} | {r['stargazers_count']} | {r['forks_count']} |")
    p=ROOT/'README.md'; s=p.read_text(); a,b=s.split('<!-- inventory:start -->'); _,c=b.split('<!-- inventory:end -->'); p.write_text(a+'<!-- inventory:start -->\nUpdated '+stamp+'; excludes this profile repository.\n\n'+'\n'.join(rows)+'\n<!-- inventory:end -->'+c)
    (ROOT/'assets/github.svg').write_text(render(vals,'Updated '+stamp+' | Public projects only'))
if __name__=='__main__': main()
