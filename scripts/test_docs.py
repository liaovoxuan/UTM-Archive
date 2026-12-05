"""Verify public documentation structure, official references and site integration."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.guides=[];self.links=[];self.images=[]
    def handle_starttag(self,tag,attrs):
        data=dict(attrs)
        if data.get('id'):self.ids.append(data['id'])
        if 'data-guide' in data:self.guides.append(data)
        if tag=='a':self.links.append(data.get('href',''))
        if data.get('src'):self.images.append(data['src'])


class DocsTests(unittest.TestCase):
    def setUp(self):
        self.source=(ROOT/'docs/index.html').read_text()
        self.page=Page();self.page.feed(self.source)
        self.manifest=json.loads((ROOT/'docs/guides.json').read_text())

    def test_every_guide_has_a_real_heading_and_official_sources(self):
        records=self.manifest['guides']
        self.assertEqual(len(records),11)
        self.assertEqual(len(self.page.ids),len(set(self.page.ids)))
        self.assertEqual({x['id'] for x in records},{x['id'] for x in self.page.guides})
        for guide in records:
            with self.subTest(guide=guide['id']):
                self.assertTrue(guide['officialSources'])
                for url in guide['officialSources']:
                    self.assertEqual(urlsplit(url).netloc,'docs.getutm.app')
                    self.assertIn(url,self.page.links)
                self.assertIn('#'+guide['id'],self.page.links)
        backends={x['id']:x['backends'] for x in records}
        self.assertEqual(backends['port-forwarding'],['qemu'])
        self.assertEqual(backends['apple-features'],['apple'])

    def test_local_links_and_assets_resolve(self):
        for href in self.page.links+self.page.images:
            parsed=urlsplit(href)
            if parsed.scheme or parsed.netloc:continue
            if not parsed.path:
                if parsed.fragment:self.assertIn(parsed.fragment,self.page.ids)
            else:
                target=(ROOT/'docs'/unquote(parsed.path)).resolve()
                self.assertTrue(target.exists(),href)

    def test_existing_pages_expose_documentation(self):
        self.assertIn('docs/index.html',(ROOT/'index.html').read_text())
        self.assertIn('docs/index.html',(ROOT/'submit.html').read_text())
        self.assertIn('docs/index.html?backend=',(ROOT/'assets/app.js').read_text())
        self.assertIn('UTM_DOC_TRANSLATIONS',(ROOT/'assets/i18n.js').read_text())
        self.assertIn('docs-translations.js',self.source)

    def test_scope_and_version_limits_are_stated(self):
        # Prevent regressions that turn backend-specific instructions into universal promises.
        for phrase in ['Emulated VLAN','macOS 14+','macOS 15+','本站起步建议（不是官方最低要求）','扩展卷','删除非可移动盘会删除其数据','不能靠改架构下拉框变成 ARM 系统']:
            self.assertIn(phrase,self.source)
        self.assertNotIn('<iframe',self.source)
        self.assertNotIn('onclick=',self.source)


if __name__=='__main__':unittest.main()
