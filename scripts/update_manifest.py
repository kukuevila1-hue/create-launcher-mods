import hashlib, json, os, pathlib, re, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / 'modrinth-mods.json').read_text(encoding='utf-8'))
REPO = os.environ.get('GITHUB_REPOSITORY', '')
BRANCH = os.environ.get('GITHUB_REF_NAME', 'main')
mods = list(BASE)
names = {x['filename'].lower() for x in mods}
for path in sorted((ROOT / 'custom-mods').glob('*.jar')):
    if not REPO:
        raise SystemExit('Set GITHUB_REPOSITORY')
    if not re.fullmatch(r'[A-Za-z0-9_+(). -]+[.]jar', path.name, re.I):
        raise SystemExit(f'Invalid filename: {path.name}')
    if path.name.lower() in names:
        raise SystemExit(f'Duplicate filename: {path.name}')
    names.add(path.name.lower())
    digest = hashlib.sha512()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(block)
    if path.stat().st_size == 0 or path.stat().st_size > 512 * 1024 * 1024:
        raise SystemExit(f'Invalid file size: {path.name}')
    url = 'https://raw.githubusercontent.com/{}/{}/custom-mods/{}'.format(REPO, urllib.parse.quote(BRANCH, safe=''), urllib.parse.quote(path.name))
    mods.append({'name': path.stem, 'filename': path.name, 'url': url, 'sha512': digest.hexdigest(), 'size': path.stat().st_size})
result = {'format': 1, 'minecraft': '1.20.1', 'loader': 'neoforge-47.1.106', 'version': '1.0.0', 'mods': mods}
(ROOT / 'modlist.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + chr(10), encoding='utf-8')
