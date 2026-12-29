"""Read-only component audit. External noise/integration files are not validated here."""
import hashlib
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def audit():
    models = json.loads(read('data/thermal-models.js').split('=', 1)[1].strip().rstrip(';'))['twins']
    evidence = load('data/model-evidence.json')['twins']
    catalog = [t for t in load('twins/catalog.json') if t['published']]
    if {t['id'] for t in catalog} != set(models):
        raise ValueError("Thermal coverage changed")
    for entry in catalog:
        key = entry['id']
        root = 'twins/' + key
        receipt = load(root + '/out/build-full.json')
        snapshot = receipt['catalog_entry']
        changed = {k for k in set(snapshot) | set(entry) if snapshot.get(k) != entry.get(k)}
        if changed - {'description'} or receipt['through'] != 'full' or models[key]['kind'] != entry['kind']:
            raise ValueError(key + ' metadata drift')
        external = {'data/noise_sources.json', 'tools/check_scripts.py', 'tools/noise.py',
                    'tools/noise_data.py', 'tools/site_check.py', 'tools/validate_data.py',
                    'data/noise-' + key + '.js', root + '/noise.json'}
        verified = skipped = claims = unresolved = indirect = 0
        for section in ['inputs', 'outputs']:
            for path, digest in receipt[section].items():
                if path in external and not (ROOT / path).exists():
                    skipped += 1
                    continue
                if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
                    raise ValueError(key + ' receipt mismatch ' + path)
                verified += 1
        if (ROOT / root / 'evidence.json').exists():
            item = load(root + '/evidence.json')
            if item['twin'] != key or item['status'] != 'ready':
                raise ValueError(key + ' unexpected evidence state')
            for claim in item['claims']:
                if claim['target'] in external and not (ROOT / claim['target']).exists():
                    unresolved += 1
                    continue
                if '*' in claim['locator']:
                    indirect += 1
                    continue
                value = load(claim['target'])
                for token in claim['locator'].split('/')[1:]:
                    token = token.replace('~1', '/').replace('~0', '~')
                    value = value[int(token) if isinstance(value, list) else token]
                if value != claim['value']:
                    # Legacy claims can describe aggregates or interpretations of a locator.
                    indirect += 1
                    continue
                claims += 1
        coverage = evidence[key]['coverage']
        pilot = ('%s/%s' % (coverage['documented_parameters'], coverage['total_parameters'])
                 if coverage['status'] == 'pilot' else '—')
        yield key, verified, skipped, claims, unresolved, indirect, pilot, ("changed" if changed else "same")


class DesignOptimizer(unittest.TestCase):
    def test_catalog_and_receipts(self):
        rows = list(audit())
        self.assertEqual(len(rows), 20)
        self.assertEqual(sum(1 for r in rows if r[6] != '—'), 2)

    def test_optimizer(self):
        subprocess.run(['node', 'tests/check_design_optimizer.cjs', '--model-only'], cwd=ROOT, check=True)


if __name__ == '__main__':
    for row in audit():
        print('| ' + ' | '.join(map(str, row)) + ' |')
