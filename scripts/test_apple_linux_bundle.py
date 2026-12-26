"""Protect complete Apple Linux delivery and prevent OS data being packaged."""
import copy
import hashlib
import json
import plistlib
import unittest
import zipfile
from pathlib import Path
from asif_empty import verify_empty_asif
from installation_notes import render_notes

ROOT = Path(__file__).resolve().parents[1]
ID = 'linux-generic-apple-aarch64'


class AppleLinuxBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meta = next(m for m in json.loads((ROOT / 'catalog.json').read_text())['items'] if m['id'] == ID)
        cls.source = plistlib.loads((ROOT / 'templates' / (ID + '.utm') / 'config.plist').read_bytes())
        cls.audit = json.loads((ROOT / 'docs/linux-apple-validation.json').read_text())

    def test_download_contains_complete_original_structure(self):
        self.assertEqual(self.meta['delivery'], 'utm-bundle')
        self.assertTrue(self.meta['download'].endswith('.utm.zip'))
        self.assertEqual(self.meta['diskFormat'], 'asif')
        self.assertEqual(self.meta['minimumHost'], 'Apple Silicon · macOS 26+')
        with zipfile.ZipFile(ROOT / self.meta['download']) as archive:
            prefix = ID + '.utm/'
            self.assertEqual({Path(name).parts[0] for name in archive.namelist()}, {ID + '.utm'})
            self.assertEqual(archive.testzip(), None)
            self.assertFalse(any(name.endswith(('Create.command', '.iso', '.ipsw', '.dmg')) for name in archive.namelist()))
            config = plistlib.loads(archive.read(prefix + 'config.plist'))
            self.assertEqual(config, self.source)
            self.assertEqual(config['Information']['Notes'], render_notes(self.meta))
            self.assertEqual(self.meta['diskBytes'], 128 * 1024**3)
            for name, digest in self.audit['source_files_sha256'].items():
                if name != 'config.plist':
                    self.assertEqual(hashlib.sha256(archive.read(prefix + name)).hexdigest(), digest)
            self.assertEqual(archive.getinfo(prefix + self.meta['diskFile']).file_size, 4194304)
            self.assertTrue(verify_empty_asif(archive.read(prefix + self.meta['diskFile']), self.meta['diskBytes']))

    def test_modified_asif_is_rejected(self):
        disk = ROOT / 'templates' / (ID + '.utm') / Path(self.meta['diskFile']).name
        changed = bytearray(disk.read_bytes())
        changed[1024 * 1024] = 1
        with self.assertRaises(AssertionError):
            verify_empty_asif(changed, self.meta['diskBytes'])
        with self.assertRaises(AssertionError):
            verify_empty_asif(disk.read_bytes(), 32 * 1024**3)

    def test_original_settings_and_files_preserved(self):
        reference = Path('/Volumes/MacD/Linux .utm')
        if not reference.is_dir():
            self.skipTest('Optional local reference is not mounted')
        original = plistlib.loads((reference / 'config.plist').read_bytes())
        without_notes = copy.deepcopy(self.source)
        without_notes['Information'].pop('Notes')
        self.assertEqual(original, without_notes)
        self.assertIsInstance(self.source['System']['GenericPlatform']['machineIdentifier'], bytes)
        for name, digest in self.audit['source_files_sha256'].items():
            self.assertEqual(hashlib.sha256((reference / name).read_bytes()).hexdigest(), digest)
        self.assertTrue(self.audit['source_disks_copied'])
        self.assertTrue(self.audit['source_efi_copied'])
        self.assertFalse(self.audit['bundled_installed_disk'])


if __name__ == '__main__':
    unittest.main()
