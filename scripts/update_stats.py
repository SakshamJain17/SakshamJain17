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
history = '```text\n' + '\n'.join(lines) + f'\n```\n<sub>{scope} repositories created per year, including forks and iterations. Updated {now} UTC.</sub>'
p = Path('README.md')
text = p.read_text()
for key, content in [('STATS', stats), ('HISTORY', history)]:
    text, count = re.subn(f'<!-- {key}:START -->.*?<!-- {key}:END -->',lambda _: f'<!-- {key}:START -->\n{content}\n<!-- {key}:END -->', text, flags=re.S)
    if count != 1:
        raise RuntimeError(f'Expected exactly one {key} block')
p.write_text(text)
print(f'Updated {scope.lower()} statistics for {len(repos)} repositories')
