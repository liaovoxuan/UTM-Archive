"""Check real m68k release files and keep source installer/ROM data out."""
import hashlib,json,plistlib,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class M68kPackages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=json.loads((ROOT/'catalog.json').read_text())
        cls.items=[m for m in cls.catalog['items'] if m['architecture']=='m68k']
        cls.audit=json.loads((ROOT/'docs/m68k-audit.json').read_text())
    def test_all_nine_versions_and_validation_scope(self):
        self.assertEqual({m['name'] for m in self.items},{'System 7.1','System 7.1.1','System 7.1.2','System 7.5.3','Mac OS 7.5.5','Mac OS 7.6.0','Mac OS 7.6.1','Mac OS 8.0','Mac OS 8.1'})
        self.assertEqual([m['name'] for m in self.items if m['status']=='verified'],['System 7.1'])
        self.assertFalse(self.audit['installer_bundled']);self.assertFalse(self.audit['rom_bundled'])
    def test_archive_has_only_fresh_storage_and_empty_external_slots(self):
        for m in self.items:
            with self.subTest(vm=m['id']),zipfile.ZipFile(ROOT/m['download']) as z:
                p=m['id']+'.utm/'
                self.assertEqual(set(z.namelist()),{p+n for n in ['config.plist','README.md','LICENSE.upstream','CONTENT-MANIFEST.json','Data/pram.bin','Data/disk-0.qcow2']})
                self.assertEqual(z.read(p+'Data/pram.bin'),bytes(512))
                c=plistlib.loads(z.read(p+'config.plist'));drives=c['Drive']
                self.assertEqual(c['System']['Target'],'q800');self.assertFalse(c['QEMU']['UEFIBoot'])
                self.assertEqual(len({d['Identifier'] for d in drives}),5)
                self.assertEqual([d['ImageType'] for d in drives],['BIOS','Disk','CD','Disk','Disk'])
                self.assertTrue(all('ImageName' not in drives[i] for i in [0,2,3]))
                self.assertEqual([drives[i]['Interface'] for i in [2,3,4]],['SCSI']*3)
                text=c['Information']['Notes']
                for word in ['Quadra 800 ROM','HFS','PRAM','clear media','512-byte']:self.assertIn(word,text)
                self.assertNotIn('macos71_Install.img',text)
    def test_local_system71_settings_are_preserved_without_media(self):
        source=Path('/Volumes/MacD/镜像/Start Boot Option/utmconfigs-main/System 7.1 (Installer).utm/config.plist')
        if not source.is_file():self.skipTest('Optional local reference not mounted')
        raw=source.read_bytes();before=plistlib.loads(raw)
        m=next(m for m in self.items if m['id']=='system-7-1-m68k')
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m['referenceComparison']['source_config_sha256'])
        after=plistlib.loads((ROOT/'templates/system-7-1-m68k.utm/config.plist').read_bytes())
        for k in m['referenceComparison']['compared']:self.assertEqual(before[k],after[k])
        self.assertFalse(m['validation']['guest_boot_retested'])

if __name__=='__main__':unittest.main()
