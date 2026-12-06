"""Guard media handling and OS-specific installation constraints in shipped notes."""
import json
import plistlib
import re
import unittest
import zipfile
from pathlib import Path
from installation_notes import guide_for,render_notes,source_metadata

ROOT=Path(__file__).resolve().parents[1]


class InstallationNotesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=json.loads((ROOT/'catalog.json').read_text())
        cls.meta={m['id']:m for _,m in source_metadata(ROOT)}
        cls.guides=json.loads((ROOT/'docs/installation-guides.json').read_text())['guides']

    def test_every_download_and_source_has_two_readable_languages(self):
        entries=self.catalog['items']+self.catalog['legacyDownloads']
        self.assertEqual(sum(bool(m.get('download')) for m in entries),57)
        for path,m in source_metadata(ROOT):
            with self.subTest(configuration=m['id']):
                g=self.guides[m['id']]
                self.assertEqual(g,guide_for(m))
                self.assertTrue(all(g[lang] and all(g[lang]) for lang in ['zh','en']))
                self.assertFalse(re.search('[\u3400-\u9fff]',' '.join(g['en'])))
                self.assertTrue(g['references'])
                p=path.parent/('hardware-profile.plist' if m.get('delivery')=='local-creation' else 'config.plist')
                c=plistlib.loads(p.read_bytes())
                notes=c['InstallationNotes'] if m.get('delivery')=='local-creation' else c['Information' if c['ConfigurationVersion']==4 else 'Info']['Notes']
                self.assertEqual(notes,render_notes(m))
        for m in entries:
            if not m.get('download'):continue
            with zipfile.ZipFile(ROOT/m['download']) as z:
                prefix=m['id']+('.apple-preset/' if m.get('delivery')=='local-creation' else '.utm/')
                readme=z.read(prefix+'README.md').decode()
                self.assertIn(render_notes(m),readme)

    def test_nt_family_does_not_eject_the_source_cd_at_first_restart(self):
        for ident in ['windows-nt4-i386','windows-2000-i386','windows-xp-i386','windows-xp-x86_64']:
            with self.subTest(configuration=ident):
                text=' '.join(self.guides[ident]['en'])
                self.assertRegex(text,r'(?i)keep the (?:NT )?CD mounted|CD mounted through')
                self.assertIn('desktop',text)
        text=' '.join(self.guides['windows-nt4-i386']['en'])
        for required in ['MSCDEX','FAT16','WINNT /B','rather than reformatting']:
            self.assertIn(required,text)

    def test_classic_mac_and_intel_mac_use_distinct_disk_formats(self):
        for ident,g in self.guides.items():
            if ident.startswith('os-x-') and ident!='os-x-10-8-x86_64':
                self.assertIn('Apple Partition Map',' '.join(g['en']))
        text=' '.join(self.guides['os-x-10-8-x86_64']['en'])
        for required in ['GUID','Journaled','Do not erase EFI-LEGACY','Retain EFI-LEGACY']:
            self.assertIn(required,text)
        for ident in ['mac-os-9-1-ppc','mac-os-9-2-1-ppc','mac-os-9-2-2-ppc']:
            self.assertIn('uncheck “Update Apple Hard Disk Drivers”',' '.join(self.guides[ident]['en']))

    def test_apple_restore_and_linux_media_have_distinct_lifetimes(self):
        mac=' '.join(self.guides['macos-12-plus-apple-aarch64']['en'])
        self.assertIn('not a virtual CD',mac)
        self.assertIn('auxiliary storage',mac)
        linux=' '.join(self.guides['linux-generic-apple-aarch64']['en'])
        self.assertIn('eject or clear the Linux ISO',linux)
        self.assertIn('EFI variable storage',linux)

    def test_manual_linux_and_validation_limits_are_retained(self):
        self.assertIn('sys mode',' '.join(self.guides['alpine-3-21-arm64']['en']))
        self.assertIn('arch-chroot',' '.join(self.guides['archlinux-x86_64']['en']))
        current={m['id']:m for m in self.catalog['items']}
        self.assertEqual(current['sierra-10-12']['status'],'blocked')
        self.assertEqual(current['windows-xp-x86_64']['status'],'static')
        self.assertEqual(sum(m['status']=='verified' for m in current.values()),10)


if __name__=='__main__':unittest.main()
