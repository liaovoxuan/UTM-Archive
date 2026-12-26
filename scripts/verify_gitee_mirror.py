"""Verify anonymous, immutable Gitee package downloads before enabling routing."""
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REVISION = '9f1bafc068917592c284391e8fabf9d690d5cc02'
REPOSITORY = 'https://gitee.com/liao-boxuan/UTM-Archive'


def verify(row):
    expected, name = row.split()
    assert '/' not in name and name.endswith('.zip')
    path = 'downloads/' + name
    url = f'{REPOSITORY}/raw/{REVISION}/{path}'
    # No account, cookies or token: this must work for anonymous visitors.
    with urllib.request.urlopen(url, timeout=25) as response:
        body = response.read()
        assert response.status == 200, path
        assert body.startswith(b'PK'), f'Not a ZIP: {path}'
        assert hashlib.sha256(body).hexdigest() == expected, f'Hash mismatch: {path}'
        return path, {'sha256': expected, 'bytes': len(body)}


def main():
    checksums = (ROOT / 'downloads/SHA256SUMS.txt').read_bytes()
    with urllib.request.urlopen(f'{REPOSITORY}/raw/{REVISION}/downloads/SHA256SUMS.txt', timeout=25) as response:
        assert response.status == 200 and response.read() == checksums, 'Mirror checksum list is stale'
    rows = checksums.decode().splitlines()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        files = dict(pool.map(verify, filter(str.strip, rows)))
    catalog = json.loads((ROOT / 'catalog.json').read_text())
    for item in catalog['items']:
        if item.get('download'):
            assert files[item['download']]['sha256'] == item['sha256'], item['id']
    manifest = {'repository': REPOSITORY, 'revision': REVISION,
                'verifiedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'verification': 'Anonymous HTTPS GET, ZIP signature and SHA-256 compared with the published checksum list.',
                'files': files}
    target = ROOT / 'docs/download-mirror-audit.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    # Preserve the existing explicit approval; verification cannot grant it.
    config_path = ROOT / 'assets/download-mirror.js'
    previous = json.loads(config_path.read_text().split('=', 1)[1].rstrip(';\n'))
    config = {**manifest, 'geolocationEnabled': previous.get('geolocationEnabled') is True}
    (ROOT / 'assets/download-mirror.js').write_text('window.UTM_DOWNLOAD_MIRROR=' + json.dumps(config, ensure_ascii=False, indent=2) + ';\n')
    print(f'Verified {len(files)} mirrored ZIPs; all current catalog downloads match.', flush=True)


if __name__ == '__main__':
    main()
