"""Exercise profile application without contacting UTM or changing any existing VM."""
import copy
import hashlib
import json
import plistlib
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ApplePresetTests(unittest.TestCase):
    def test_apple_script_compiles_against_installed_utm(self):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(['osacompile','-o',str(Path(td)/'Create.scpt'),str(ROOT/'scripts/apple-kit/Create.applescript')],check=True,capture_output=True)
        subprocess.run(['zsh','-n',str(ROOT/'scripts/apple-kit/Create.command')],check=True)

    def test_hardware_and_notes_change_while_fresh_platform_identity_survives(self):
        for folder in (ROOT/'presets/apple').iterdir():
            with self.subTest(preset=folder.name), tempfile.TemporaryDirectory() as td:
                profile=plistlib.loads((folder/'hardware-profile.plist').read_bytes())
                fresh={'Backend':'Apple','ConfigurationVersion':4,'System':{
                    'Architecture':'aarch64','CPUCount':2,'MemorySize':2048,
                    'Boot':{'OperatingSystem':profile['GuestOS'],'EfiVariableStoragePath':'fresh-efi.fd'},
                    'MacPlatform':{'HardwareModel':b'fresh-hardware','MachineIdentifier':b'fresh-id','AuxiliaryStoragePath':'fresh-aux'}},
                    'Information':{'UUID':'fresh-vm','Name':'fresh-name'},'Network':[{'MacAddress':'02:01:02:03:04:05','Mode':'Shared'}],
                    'Drive':[{'Identifier':'fresh-drive','ImageName':'fresh.img'}],
                    'Display':[],'Virtualization':{},'Serial':[{'Mode':'Ptty'}]}
                before=copy.deepcopy(fresh)
                path=Path(td)/'config.plist';path.write_bytes(plistlib.dumps(fresh))
                subprocess.run(['osascript','-l','JavaScript',str(ROOT/'scripts/apple-kit/Apply-profile.js'),str(path),str(folder/'hardware-profile.plist')],check=True,capture_output=True)
                result=plistlib.loads(path.read_bytes())
                for key in ('Drive','Network'):
                    self.assertEqual(before[key],result[key])
                self.assertEqual({k:v for k,v in result['Information'].items() if k!='Notes'},before['Information'])
                self.assertEqual(result['Information']['Notes'],profile['InstallationNotes'])
                for key in ('MacPlatform','Boot'):
                    self.assertEqual(before['System'][key],result['System'][key])
                for key in ('CPUCount','MemorySize'):
                    self.assertEqual(profile['System'][key],result['System'][key])
                for key in ('Display','Virtualization','Serial'):
                    self.assertEqual(profile[key],result[key])

    def test_profiles_match_working_source_hardware(self):
        report=json.loads((ROOT/'docs/apple-presets.json').read_text())
        self.assertTrue(report['sources_untouched'])
        self.assertFalse(report['bundled_disks'])
        for folder in (ROOT/'presets/apple').iterdir():
            meta=json.loads((folder/'recipe.json').read_text())
            self.assertEqual(meta['status'],'static')
            self.assertFalse(meta['profileComparison']['guest_boot_retested'])
            reference=Path('/Volumes/MacD')/('macOS.utm' if meta['family']=='macOS' else 'Kali （Apple）.utm')/'config.plist'
            if not reference.exists():
                continue  # Source volumes are optional for tests on another computer.
            raw=reference.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),meta['profileComparison']['source_config_sha256'])
            source=plistlib.loads(raw)
            profile=plistlib.loads((folder/'hardware-profile.plist').read_bytes())
            for key in ('CPUCount','MemorySize','Architecture'):
                self.assertEqual(source['System'][key],profile['System'][key])
            for key in ('Display','Virtualization','Serial'):
                self.assertEqual(source[key],profile[key])
            self.assertEqual([{'Mode':n['Mode']} for n in source['Network']],profile['Network'])


if __name__=='__main__':unittest.main()
