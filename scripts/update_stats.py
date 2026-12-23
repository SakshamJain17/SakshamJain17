"""Refresh profile stats. Optional PROFILE_STATS_TOKEN must read all owned repos."""
import collections, datetime, json, os, re, urllib.request
from pathlib import Path
OWNER = 'SakshamJain17'
private_token = os.getenv('PROFILE_STATS_TOKEN', '').strip()
token = private_token or os.getenv('GITHUB_TOKEN', '')
headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-stats'}
if token:
    headers['Authorization'] = 'Bearer ' + token
repos = []
for page in range(1, 100):
    endpoint = (f'https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}' if private_token else f'https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}')
    with urllib.request.urlopen(urllib.request.Request(endpoint, headers=headers)) as response:
        batch = json.load(response)
    repos.extend(r for r in batch if r['owner']['login'].lower() == OWNER.lower())
    if len(batch) < 100:
        break
public = sum(not r['private'] for r in repos)
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
if private_token:
    stats = f'| Public repos | Total repos | Private repos | First repository |\n| :---: | :---: | :---: | :---: |\n| **{public}** | **{len(repos)}** | **{len(repos)-public}** | **Sep 26, 2020** |\n\n<sub>Updated {now} UTC. Full-account counts; token must have access to all owned repositories.</sub>'
else:
    stats = f'| Public repos · auto-updated | Total · Dec 23, 2026 snapshot | Private · Dec 23, 2026 snapshot |\n| :---: | :---: | :---: |\n| **{public}** | **88** | **31** |\n\n<sub>Public count updated {now} UTC. Total/private counts are dated snapshots. Configure PROFILE_STATS_TOKEN to refresh the full account.</sub>'
years = collections.Counter(r['created_at'][:4] for r in repos)
lines = [f'{year}  {"█" * count:<35} {count:>3}' for year, count in sorted(years.items())]
scope = 'All owned' if private_token else 'Public'
def draw_history(years, date):
    from html import escape
    width, height = 1000, 420
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="All owned repositories created per year">', '<rect width="1000" height="420" rx="18" fill="#0d1724"/>', '<text x="42" y="48" fill="#eef5fc" font-family="Arial,sans-serif" font-size="24" font-weight="700">FROM DAY ONE</text>', f'<text x="42" y="78" fill="#99aec4" font-family="Arial,sans-serif" font-size="14">{sum(years.values())} total repositories · public + private · created per year</text>']
    max_value = max(years.values(), default=1)
    for index, (year, count) in enumerate(sorted(years.items())):
        x = 100 + index * 125
        bar = count / max_value * 210
        y = 322 - bar
        parts += [f'<line x1="{x}" y1="110" x2="{x}" y2="322" stroke="#1c2b3c"/>', f'<rect x="{x-25}" y="{y}" width="50" height="{bar}" rx="6" fill="{("#75e0c1" if index == len(years)-1 else "#67bfff")}"/>', f'<text x="{x}" y="{y-12}" fill="#e5f2ff" text-anchor="middle" font-family="monospace" font-size="18">{count}</text>', f'<text x="{x}" y="350" fill="#b9ccdf" text-anchor="middle" font-family="monospace" font-size="16">{escape(year)}</text>']
    parts += [f'<text x="42" y="391" fill="#8fa5bd" font-family="Arial,sans-serif" font-size="12">Updated {escape(date)} UTC · Includes forks and project iterations.</text>', '</svg>']
    Path('assets').mkdir(exist_ok=True)
    Path('assets/history.svg').write_text(''.join(parts))

if private_token:
    draw_history(years, now)
history = f'![From day one — all owned repositories created per year](assets/history.svg)\n\n<sub>All owned repositories, public and private. Updated {now} UTC. Counts include forks and project iterations.</sub>'
p = Path('README.md')
text = p.read_text()
for key, content in ([('STATS', stats), ('HISTORY', history)] if private_token else [('STATS', stats)]):
    text, count = re.subn(f'<!-- {key}:START -->.*?<!-- {key}:END -->',lambda _: f'<!-- {key}:START -->\n{content}\n<!-- {key}:END -->', text, flags=re.S)
    if count != 1:
        raise RuntimeError(f'Expected exactly one {key} block')
p.write_text(text)
print(f'Updated {scope.lower()} statistics for {len(repos)} repositories')
