#!/usr/bin/env python3
"""Independently verify published archives, not just their source recipes."""
import hashlib,json,plistlib,subprocess,tempfile,zipfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from efi_fat16 import EfiFat16
from installation_notes import render_notes
from asif_empty import verify_empty_asif
ROOT=Path(__file__).resolve().parents[1]

def sha(data):return hashlib.sha256(data).hexdigest()

def main():
    catalog=json.loads((ROOT/'catalog.json').read_text())
    entries=catalog['items']+catalog.get('legacyDownloads',[]);seen=set();identities=set();checked=0
    for m in entries:
        assert m['id'] not in seen;seen.add(m['id'])
        if m['status']=='blocked':
            assert not m.get('download'), 'Blocked packages must have no download'
            continue
        archive=ROOT/m['download']
        assert archive.is_file() and sha(archive.read_bytes())==m['sha256']
        with zipfile.ZipFile(archive) as z:
            if m.get('diskFormat')!='raw':
                assert z.testzip() is None
            if m.get('delivery')=='local-creation':
                prefix=m['id']+'.apple-preset/'
                expected={'Create.command','Create.applescript','Apply-profile.js','hardware-profile.plist','README.md','LICENSE','CONTENT-MANIFEST.json'}
                assert set(z.namelist())=={prefix+name for name in expected}
                manifest=json.loads(z.read(prefix+'CONTENT-MANIFEST.json'))
                assert manifest['no_installed_disk'] and manifest['no_installer_image'] and manifest['no_bundled_disk']
                assert set(manifest['files'])==expected-{'CONTENT-MANIFEST.json'}
                for name,digest in manifest['files'].items():assert sha(z.read(prefix+name))==digest
                profile=plistlib.loads(z.read(prefix+'hardware-profile.plist'))
                assert profile['Backend']=='Apple' and profile['System']['Architecture']=='aarch64'
                assert profile['DiskMiB']*1048576==m['diskBytes']
                assert profile['System']['MemorySize']==m['memoryMiB'] and profile['System']['CPUCount']==m['cores']
                assert set(profile)=={'GuestOS','DiskMiB','Backend','ConfigurationVersion','System','Display','Virtualization','Serial','Network','InstallationNotes'}
                assert profile['InstallationNotes']==render_notes(m)
                assert set(profile['System'])=={'Architecture','CPUCount','MemorySize'}
                assert profile['Network']==[{'Mode':'Shared'}]
                assert not any(x in str(profile) for x in ['MacPlatform','MachineIdentifier','GenericPlatform','UUID','/Users/','/Volumes/'])
                assert (z.getinfo(prefix+'Create.command').external_attr>>16)&0o111
                assert m['status']=='static' and not m.get('validation'), 'Do not inherit runtime verification for a creation kit'
                checked+=1
                continue
            if m.get('backend')=='Apple Virtualization':
                prefix=m['id']+'.utm/'
                expected={prefix+name for name in ['config.plist','README.md','LICENSE','CONTENT-MANIFEST.json',m['diskFile'],'Data/efi_vars.fd']}
                assert set(z.namelist())==expected
                assert not any(n.endswith(('Create.command','.iso','.ipsw','.dmg')) for n in z.namelist())
                c=plistlib.loads(z.read(prefix+'config.plist'))
                assert c['Backend']=='Apple' and c['System']['Architecture']=='aarch64'
                assert c['System']['Boot']['UEFIBoot'] and c['System']['Boot']['OperatingSystem']=='Linux'
                assert isinstance(c['System']['GenericPlatform']['machineIdentifier'],bytes)
                assert c['Information']['Notes']==render_notes(m)
                assert c['Information']['UUID'] not in identities;identities.add(c['Information']['UUID'])
                assert b'/Users/' not in z.read(prefix+'config.plist') and b'/Volumes/' not in z.read(prefix+'config.plist')
                manifest=json.loads(z.read(prefix+'CONTENT-MANIFEST.json'))
                assert manifest['no_installer_image'] and manifest['no_installed_disk'] and manifest['disk_guest_data_all_zero']
                assert set(manifest['files'])=={name[len(prefix):] for name in expected}-{ 'CONTENT-MANIFEST.json' }
                assert m['diskFormat']=='asif'
                verify_empty_asif(z.read(prefix+m['diskFile']),m['diskBytes'])
                for name,digest in manifest['files'].items():
                    hashed=hashlib.sha256()
                    with z.open(prefix+name) as stream:
                        for chunk in iter(lambda:stream.read(1024*1024),b''):
                            hashed.update(chunk)
                    assert hashed.hexdigest()==digest
                assert m['status']=='verified' and m['validation']['method']=='user-confirmed-local-reference'
                checked+=1
                continue
            prefix=m['id']+'.utm/'
            names=z.namelist()
            assert all(n.startswith(prefix) and '..' not in Path(n).parts for n in names)
            relative=[n[len(prefix):] for n in names]
            expected={'config.plist','README.md','CONTENT-MANIFEST.json',m['diskFile']}
            recipe=ROOT/m['recipePath'] if m.get('recipePath') else ROOT/'templates'/(m['id']+'.utm')
            expected|={m.get('fileDestinations',{}).get(p.name,p.name) for p in recipe.iterdir() if p.name not in ['recipe.json','config.plist']}
            if m['license']=='MIT':expected.add('LICENSE')
            assert set(relative)==expected, (m['id'],set(relative)^expected)
            c=plistlib.loads(z.read(prefix+'config.plist'))
            info=c['Information'] if c['ConfigurationVersion']==4 else c['Info']
            assert info['Notes']==render_notes(m), m['id']+' installation notes are stale'
            manifest=json.loads(z.read(prefix+'CONTENT-MANIFEST.json'))
            assert manifest['no_installed_disk'] and manifest['no_installer_image']
            assert set(manifest['files'])==set(relative)-{'CONTENT-MANIFEST.json'}
            for name,digest in manifest['files'].items():assert sha(z.read(prefix+name))==digest
            for n in names:
                assert not n.lower().endswith(('.iso','.dmg','.cdr','.vhd','.vhdx','.vdi','.vmdk','.ova','.ovf','.ipsw','.img'))
            uid=c.get('Information',{}).get('UUID') or c.get('System',{}).get('SystemUUID')
            assert uid not in identities;identities.add(uid)
            assert b'/Users/' not in z.read(prefix+'config.plist') and b'/Volumes/' not in z.read(prefix+'config.plist')
            with tempfile.TemporaryDirectory(prefix='utm-archive-check-') as td:
                target=Path(td)/'target.qcow2';target.write_bytes(z.read(prefix+m['diskFile']))
                info=json.loads(subprocess.check_output(['qemu-img','info','--output=json',str(target)]))
                assert info['format']=='qcow2' and not info.get('backing-filename')
                assert info['virtual-size']==m['diskBytes']
                mapping=json.loads(subprocess.check_output(['qemu-img','map','--output=json',str(target)]))
                assert all(x.get('zero') for x in mapping), m['id']+' contains nonzero guest bytes'
                subprocess.run(['qemu-img','check','-q',str(target)],check=True)
                for asset in m.get('bootAssets',[]):
                    assert sha(z.read(prefix+asset['path']))==asset['sha256']
                if m.get('bootloaderAudit'):
                    assert manifest['bootloader']==m['bootloaderAudit']
                    boot=Path(td)/'boot.qcow2';boot.write_bytes(z.read(prefix+m['bootloaderAudit']['path']))
                    raw=Path(td)/'boot.raw'
                    subprocess.run(['qemu-img','convert','-f','qcow2','-O','raw',str(boot),str(raw)],check=True)
                    volume=EfiFat16(raw.read_bytes())
                    assert volume.manifest()==m['bootloaderAudit']['manifest']
                    assert len(volume.files)==14 and all(name.startswith('EFI/') and not any(p.startswith('.') for p in name.split('/')) for name in volume.files)
                    # Scrubbing again must be a no-op: no logs, deleted entries or free-cluster residue.
                    assert volume.scrub()==volume.raw
        checked+=1
    class Links(HTMLParser):
        def handle_starttag(self,tag,attrs):
            for key,val in attrs:
                if key in ['href','src'] and val and not urlsplit(val).scheme and not val.startswith('#'):
                    assert (ROOT/unquote(urlsplit(val).path)).exists(), val
    Links().feed((ROOT/'index.html').read_text())
    checksum_lines=(ROOT/'downloads/SHA256SUMS.txt').read_text().splitlines()
    assert len(checksum_lines)==checked
    actual_archives={p.name for p in (ROOT/'downloads').glob('*.zip')}
    assert actual_archives=={Path(m['download']).name for m in entries if m.get('download')}
    print(f'PASS: {checked} archives, every checksum and content-manifest entry; bundled target disks zero, Apple kits contain no disks or machine identities, no OS media, local links.')

if __name__=='__main__':main()
