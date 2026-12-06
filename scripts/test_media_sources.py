"""Check source routing, architecture distinctions and bilingual coverage."""
import json
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'assets/media-sources.js').read_text().split('window.UTM_MEDIA_SOURCES=', 1)[1].rstrip(';\n'))


class MediaSourcesTests(unittest.TestCase):
    def test_source_policy(self):
        rows = DATA['sources']
        self.assertEqual(len(rows), len({row['id'] for row in rows}))
        hosts = {'windows': {'www.microsoft.com'}, 'apple': {'ipsw.me', 'support.apple.com'},
                 'linux': {'mirrors.ustc.edu.cn'}, 'domestic': {'www.chinauos.com', 'www.kylinos.cn',
                 'www.deepin.org', 'www.openkylin.top', 'www.openeuler.org', 'openanolis.cn'}}
        for row in rows:
            with self.subTest(source=row['id']):
                for key in ('href', 'hrefEn'):
                    url = urlparse(row[key])
                    self.assertEqual(url.scheme, 'https')
                    self.assertIn(url.hostname, hosts[row['group']])
                    self.assertFalse(re.search(r'\.(iso|ipsw|dmg|img|qcow2)$', url.path, re.I))
                for key in ('titleEn', 'descriptionEn', 'providerEn'):
                    self.assertTrue(row[key])
                    self.assertIsNone(re.search(r'[\u3400-\u9fff]', row[key]))
                self.assertTrue(set(row['architectures']) <= {'i386', 'x86_64', 'aarch64'})
                if row['group'] == 'domestic':
                    self.assertEqual(row['kind'], 'official')

    def test_package_routes(self):
        code = r"""
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
global.window={UTM_I18N:{language:'zh'}};
global.document={getElementById:()=>null};
for(const file of ['assets/media-sources.js','assets/media.js'])vm.runInThisContext(fs.readFileSync(file,'utf8'));
const route=window.UTM_MEDIA.forPackage;
const items=JSON.parse(fs.readFileSync('catalog.json','utf8')).items;
for(const p of items){
 const r=route(p);
 if(p.status==='blocked'||p.architecture==='ppc'||p.id.startsWith('windows-xp')||p.id.startsWith('windows-nt'))assert.equal(r,null,p.id);
 if(p.family==='Linux'&&p.status!=='blocked'){assert.equal(new URL(r.sources[0].url).hostname,'mirrors.ustc.edu.cn');assert.ok(r.domesticPage.includes('#domestic'));}
}
const arm=route({id:'windows-11-arm64',architecture:'aarch64'}),x64=route({id:'windows-11-x86_64',architecture:'x86_64'});
assert.ok(arm.sources[0].url.endsWith('/windows11arm64'));
assert.ok(x64.sources[0].url.endsWith('/windows11'));
assert.notEqual(arm.sources[0].url,x64.sources[0].url);
const ten=route({id:'windows-10-arm64',architecture:'aarch64'});assert.equal(ten.directCard,false);assert.ok(ten.notice.includes('ARM64'));
assert.equal(route({id:'windows-7-x86_64',family:'Windows',architecture:'x86_64'}),null);
assert.equal(route({id:'os-x-10-8',family:'macOS',architecture:'x86_64'}),null);
assert.equal(new URL(route({id:'macos-12-plus-apple-aarch64',architecture:'aarch64'}).sources[0].url).hostname,'ipsw.me');
assert.equal(new URL(route({id:'macos-10-13',family:'macOS',architecture:'x86_64'}).sources[0].url).hostname,'support.apple.com');
window.UTM_I18N.language='en';assert.ok(route({id:'windows-11-arm64',architecture:'aarch64'}).sources[0].url.includes('/en-us/'));
assert.ok(window.UTM_MEDIA.pageURL('linux','aarch64').includes('lang=en&arch=aarch64'));
"""
        subprocess.run(['node', '-e', code], cwd=ROOT, check=True, capture_output=True, text=True)


if __name__ == '__main__':
    unittest.main()
