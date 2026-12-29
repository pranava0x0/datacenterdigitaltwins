"""Guard evidence joins, origin labels and read-only catalog coverage."""
import json
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def data(name):
    text = (ROOT / 'data' / (name + '.js')).read_text()
    return json.loads(text.split(' = ', 1)[1].strip().removesuffix(';'))


DB = data('supply-atlas')
GRAPH = {row['id'] for row in data('supply_chain')['nodes']}
PARTS = {row['id'] for row in data('bom')['items']}


class SupplyAtlas(unittest.TestCase):
    def test_public_sources(self):
        self.assertEqual(DB['version'], 1)
        expected = set()

        def visit(value):
            if isinstance(value, list):
                for item in value:
                    visit(item)
            elif isinstance(value, dict):
                if 'source' in value:
                    expected.add(value['source'])
                if 'sources' in value:
                    expected.update(value['sources'])
                if 'part' in value:
                    self.assertIn(value['part'], GRAPH | PARTS)
                for item in value.values():
                    visit(item)

        visit(DB)
        for design in DB['designs'].values():
            for level, title, detail, *override in design['parts']:
                self.assertIn(level, ('Facility', 'Row', 'Rack', 'Tray'))
                self.assertTrue(title and detail)
                expected.update(override)
        self.assertEqual(set(DB['sources']), expected)
        for key, ref in DB['sources'].items():
            url = urlsplit(ref['url'])
            self.assertTrue(url.hostname and url.scheme == 'https' and not url.username, key)
            self.assertTrue(ref['publisher'] and ref['date'] and ref['title'], key)

    def test_map_and_claims(self):
        sites = {s['id']: s for s in DB['sites']}
        self.assertEqual(len(sites), len(DB['sites']))
        self.assertTrue(any(s['country'] != 'US' for s in sites.values()))
        for site in sites.values():
            self.assertRegex(site['country'], '^[A-Z]{2}$')
            self.assertRegex(site['id'], '^[a-z0-9-]+$')
            self.assertTrue(site['supplier'] and site['status'] and site['activity'])
            self.assertIn(site['sector'], DB['sectors'])
        for row in DB['constraints'] + DB['sites']:
            self.assertIn(row['source'], DB['sources'])
            if 'country' in row or 'area' in row:
                self.assertLessEqual(abs(row['lat']), 90)
                self.assertLessEqual(abs(row['lon']), 180)
            else:
                self.assertNotIn('lon', row)
                self.assertNotIn('lat', row)
        for flow in DB['flows']:
            a, b = sites[flow['from']], sites[flow['to']]
            self.assertNotEqual(a, b)
            self.assertEqual(a['source'], flow['source'])
            self.assertEqual(b['source'], flow['source'])
        for edge in DB['links']:
            self.assertTrue(all(edge[key] for key in ('supplier', 'customer', 'source', 'status', 'detail')))
        for item in DB['products']:
            self.assertTrue(item.get('part') in PARTS or item.get('design') in DB['designs'])

    def test_component_context(self):
        examples = {(r['part'], r['source']) for r in DB['context']}
        self.assertEqual(len(examples), len(DB['context']))
        self.assertIn(('thermal-storage-water-tank', 'urlSch'), examples)
        self.assertIn(('thermal-storage-water-tank', 'url115'), examples)
        self.assertIn(('water-treatment-filtration', 'waterloopp'), examples)
        self.assertTrue(all(row['detail'] for row in DB['context']))
        for item in DB['context'] + DB['products']:
            self.assertIn(item['source'], DB['sources'])

    def test_percentages(self):
        for market in DB['markets']:
            self.assertTrue(market['unit'].startswith(('Worldwide', 'Origin shares of US')))
            self.assertEqual(len(market['periods']), len(market['sources']))
            for values in market['shares'].values():
                self.assertEqual(len(values), len(market['periods']))
                self.assertTrue(all(0 <= x <= 100 for x in values))
            for period in zip(*market['shares'].values()):
                self.assertLessEqual(sum(period), 100.5)

    def test_read_only_design_keys(self):
        for ids in DB['sectors'].values():
            self.assertFalse(set(ids) - (GRAPH | PARTS))
        for key, design in DB['designs'].items():
            primary = key == 'gb300-nvl72-hall'
            bom = data('bom' if primary else 'bom-' + key)
            self.assertEqual(bom['meta'].get('twin', 'gb300-nvl72-hall'), key)
            self.assertEqual({i['id'] for i in bom['items']}, PARTS)
            if design.get('rack') != 'gb300':
                shelf = next(i for i in bom['items'] if i['id'] == 'power-shelf-33kw')
                self.assertIn('proxy', shelf['qty_note'].lower())
        self.assertEqual(next(iter(DB['designs'])), 'gb300-nvl72-hall')
        self.assertIn('6+2', str(DB['designs']['gb300-nvl72-hall']['parts']))
        self.assertIn('3+1', str(DB['designs']['schneider-rd115-rapidscale']['parts']))

    def test_scripts(self):
        html = (ROOT / 'viz/supply-atlas.html').read_text()
        inline, = re.findall(r'<script>(.*?)</script>', html, re.S)
        subprocess.run(['node', '--check'], input=inline, text=True, check=True)
        for name in ['supply-atlas', 'supply-geography']:
            subprocess.run(['node', '--check', ROOT / 'data' / (name + '.js')], check=True)
