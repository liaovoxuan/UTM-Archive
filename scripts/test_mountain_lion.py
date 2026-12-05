"""Verify Mountain Lion's boot-only EFI and user-confirmation scope."""
import json
import plistlib
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from efi_fat16 import EfiFat16

ROOT=Path(__file__).resolve().parents[1]
TEMPLATE=ROOT/'templates/os-x-10-8-x86_64.utm'


class MountainLionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'efi.raw'
            subprocess.run(['qemu-img','convert','-f','qcow2','-O','raw',str(TEMPLATE/'EFI-LEGACY.qcow2'),str(path)],check=True)
            cls.raw=path.read_bytes()

    def test_only_audited_boot_files_remain(self):
        volume=EfiFat16(self.raw)
        meta=json.loads((TEMPLATE/'recipe.json').read_text())
        self.assertEqual(volume.manifest(),meta['bootloaderAudit']['manifest'])
        self.assertEqual(len(volume.files),14)
        self.assertEqual(volume.scrub(),self.raw)

    def test_scrub_removes_added_log_and_its_allocated_data(self):
        volume=EfiFat16(self.raw);raw=bytearray(self.raw)
        # Add an artificial root log using a free cluster, without touching boot files.
        cluster=next(c for c in range(2,10000) if struct.unpack_from('<H',raw,volume.fat+c*2)[0]==0)
        record=bytearray(32);record[:11]=b'OLDLOG  TXT';record[11]=32
        struct.pack_into('<H',record,26,cluster);struct.pack_into('<I',record,28,4)
        position=next(p for p in range(volume.root,volume.root+volume.roots*32,32) if raw[p]==0)
        raw[position:position+32]=record
        for i in range(volume.nf):struct.pack_into('<H',raw,volume.fat+i*volume.spf*volume.bps+cluster*2,0xffff)
        pos=volume.cluster_offset(cluster);raw[pos:pos+4]=b'LOG!'
        dirty=EfiFat16(bytes(raw))
        self.assertIn('OLDLOG.TXT',dirty.files)
        self.assertEqual(dirty.scrub(),self.raw)

    def test_confirmation_is_not_a_new_installer_test(self):
        meta=json.loads((TEMPLATE/'recipe.json').read_text())
        config=plistlib.loads((TEMPLATE/'config.plist').read_bytes())
        self.assertEqual(meta['validation']['method'],'user-confirmed-working')
        self.assertFalse(meta['validation']['guest_boot_retested'])
        self.assertEqual((config['System']['CPU'],config['System']['CPUCount'],config['System']['Memory']),('Penryn',4,2048))
        self.assertEqual(config['System']['Architecture'],'x86_64')
        self.assertEqual(meta['diskBytes'],64*1024**3)


if __name__=='__main__':unittest.main()
