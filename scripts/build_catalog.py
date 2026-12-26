#!/usr/bin/env python3
"""Build checked-in VM templates with zero-data disks, plus disk-free Apple creation kits."""
import argparse, hashlib, json, plistlib, shutil, subprocess, zipfile
from pathlib import Path
from build_apple_presets import build as build_apple_presets
from installation_notes import render_notes, with_notes
from asif_empty import verify_empty_asif

ROOT=Path(__file__).resolve().parents[1]
FORBIDDEN={'.iso','.dmg','.cdr','.vhd','.vhdx','.vdi','.vmdk','.ova','.ovf','.ipsw'}

def sha(p):
    digest=hashlib.sha256()
    with p.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            digest.update(chunk)
    return digest.hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--only',nargs='+',help='Rebuild selected template IDs, preserving other downloads')
    args=parser.parse_args()
    selected=set(args.only or [])
    entries=[]
    for folder in sorted((ROOT/'templates').glob('*.utm')):
        m=json.loads((folder/'recipe.json').read_text())
        if selected and m['id'] not in selected:
            continue
        if m['status']=='blocked':
            entries.append(m)
            continue
        config=plistlib.loads((folder/'config.plist').read_bytes())
        dest=ROOT/'build'/folder.name
        if dest.exists():
            shutil.rmtree(dest)  # Only this script's disposable build directory.
        dest.mkdir(parents=True)
        for src in folder.iterdir():
            if src.name!='recipe.json':
                assert src.is_file() and not src.is_symlink()
                assert src.suffix not in FORBIDDEN
                target=dest/m.get('fileDestinations',{}).get(src.name,src.name)
                assert target.is_relative_to(dest) and '..' not in target.relative_to(dest).parts
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(src,target)
        config=with_notes(config,m)
        (dest/'config.plist').write_bytes(plistlib.dumps(config,sort_keys=False))
        disk=dest/m['diskFile']
        disk.parent.mkdir(exist_ok=True)
        disk_format=m.get('diskFormat','qcow2')
        assert disk_format in ('qcow2','raw','asif')
        if disk_format=='asif':
            verify_empty_asif(disk.read_bytes(),m['diskBytes'])
            extents=[]
        else:
            subprocess.run(['qemu-img','create','-q','-f',disk_format,str(disk),str(m['diskBytes'])],check=True)
            extents=json.loads(subprocess.check_output(['qemu-img','map','--output=json',str(disk)]))
        if disk_format=='raw':
            # APFS may report allocated zero blocks as data; inspect those bytes.
            with disk.open('rb') as stream:
                for extent in extents:
                    if extent.get('zero'):continue
                    stream.seek(extent['start']);remaining=extent['length']
                    while remaining:
                        chunk=stream.read(min(remaining,1024*1024))
                        assert chunk and chunk.count(0)==len(chunk), 'Never package nonzero guest storage'
                        remaining-=len(chunk)
        else:
            assert all(e.get('zero') for e in extents), 'Never package nonzero guest storage'
        if disk_format=='qcow2':
            subprocess.run(['qemu-img','check','-q',str(disk)],check=True)
        subprocess.run(['plutil','-lint',str(dest/'config.plist')],check=True,stdout=subprocess.DEVNULL)
        drives=config.get('Drive',config.get('Drives',[]))
        prefix='Data' if config.get('ConfigurationVersion')==4 else 'Images'
        for d in drives:
            name=d.get('ImageName',d.get('ImagePath'))
            if name:
                assert Path(name).name==name and (dest/prefix/name).is_file(),name
        if config.get('Info',{}).get('IconCustom'):
            assert (dest/config['Info']['Icon']).is_file()
        content_note=('本包包含配置、说明、图标、新建全零安装目标盘，以及单独审计的 UEFI / OpenCore 引导组件。\n'
                      'EFI-LEGACY.qcow2 是仅含引导文件的 EFI 卷，不是安装镜像或已安装系统盘。\n'
                      'efi_vars.fd 为上游发行包随附的变量模板，不是个人虚拟机的变量状态。\n'
                      '来源、组件许可与清理记录见 THIRD-PARTY.md。') if m.get('bootAssets') else (
                      '本包仅有配置、说明、可选图标和新建的空白 QCOW2 目标盘。\n'
                      '没有安装镜像、预装操作系统、内核、根文件系统、激活信息、账户数据、\n'
                      '宿主路径、现有 NVRAM 或 TPM 状态。UEFI 模板由 UTM 使用其配套固件和工厂变量模板。')
        if config.get('Backend')=='Apple':
            content_note=('完整 Linux 2 .utm 包：原配置（仅增加中英文安装注释）、原 ASIF 空盘与原 EFI 变量文件。\n'
                          '原盘与 Apple DiskImageKit 新建的同容量空盘逐字节对照，仅磁盘标识不同；不含安装镜像或预装系统。\n'
                          'ASIF 虚拟容量 128 GiB，当前容器 4 MiB；随写入增长，需 Apple Silicon 与 macOS 26+。\n'
                          'Complete Linux 2 .utm bundle: original settings with bilingual notes, original empty ASIF target and EFI store.\n'
                          'The target matches a fresh native Apple ASIF image except for image UUIDs. No installer or installed OS.\n'
                          '128 GiB virtual capacity, currently a 4 MiB container; grows with writes. Requires Apple Silicon and macOS 26+.')
        if m['architecture']=='m68k':
            content_note=('本包包含配置、说明、上游许可、新建全零 QCOW2 目标盘与新建的 512 字节全零 PRAM 文件。\n'
                          'ROM、安装 CD、安装硬盘和原目标盘均未复制。BIOS 和安装介质槽为空，需用户自行挂载。\n'
                          'The bundle contains settings, instructions, upstream license, a new zero-data QCOW2 target and fresh zero-filled PRAM.\n'
                          'No ROM, installer CD/disk or original target is copied. Attach your own authorized ROM and installation media to the empty slots.')
        readme=f"""# {m['name']} — UTM Archive

{m['description']}

- 架构：{m['architecture']}；后端：{m['backend']}
- 内存：{m['memoryMiB']} MiB；CPU：{m['cores']}；目标盘：{m['diskBytes']//1024**2} MiB（稀疏空盘）
- 验证：{m['statusText']}
- 来源：{m['source']}\n  {m['sourceUrl']}
- 许可：{m['license']}

## 使用

解压并双击 .utm 导入 UTM。以下内容同时写入 UTM 的注释。

{render_notes(m)}

{m['note']}

## 包内容

{content_note}
不能将空盘与结构检查通过当作安装器实测通过。

## 修订

"""+'\n'.join('- '+x for x in m['changes'])+'\n'
        (dest/'README.md').write_text(readme)
        if m['license']=='MIT':
            shutil.copyfile(ROOT/'LICENSE',dest/'LICENSE')
        files={str(f.relative_to(dest)):sha(f) for f in sorted(dest.rglob('*')) if f.is_file()}
        manifest={'no_installer_image':True,'no_installed_disk':True,'disk_guest_data_all_zero':True,'files':files}
        if m.get('bootloaderAudit'):
            manifest['target_disk_guest_data_all_zero']=manifest.pop('disk_guest_data_all_zero')
            manifest['bootloader']=m['bootloaderAudit']
        (dest/'CONTENT-MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
        archive=ROOT/'downloads'/m.get('archiveName',m['id']+'.utm.zip')
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for f in sorted(dest.rglob('*')):
                if f.is_file():
                    info=zipfile.ZipInfo(str(Path(folder.name)/f.relative_to(dest)),(2026,12,5,0,0,0))
                    info.compress_type=zipfile.ZIP_DEFLATED
                    info.external_attr=0o100644<<16
                    if f.stat().st_size>=2*1024**3:
                        with f.open('rb') as source,z.open(info,'w',force_zip64=True) as target:
                            shutil.copyfileobj(source,target,1024*1024)
                    else:
                        z.writestr(info,f.read_bytes())
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert not any(Path(n).suffix.lower() in FORBIDDEN for n in z.namelist())
        m.update(download='downloads/'+archive.name,sha256=sha(archive),bytes=archive.stat().st_size,configurationVersion=config['ConfigurationVersion'],
                 checks={'plist':True,'references':True,'emptyDisk':True,'archiveCRC':True})
        entries.append(m)
    if not selected:
        entries.append({'id':'sierra-10-12','name':'macOS 10.12 Sierra','family':'macOS','architecture':'x86_64',
        'backend':'QEMU / TCG','status':'blocked','statusText':'启动异常，暂停下载',
        'description':'同款 Virtual Intel Mac EFI / OpenCore 已复用，安装器尚未显示。',
        'note':'首次原生测试出现内核崩溃；CPU 参数对照仍未进入安装器。修复完成前不提供下载。',
        'source':'UTM Archive · 诊断中','sourceUrl':'https://github.com/liaovoxuan/UTM-Archive/issues',
        'memoryMiB':4096,'cores':4,'diskBytes':64*1024**3,'updated':'2026-12-05'})
        entries.extend(build_apple_presets())
    else:
        assert {item['id'] for item in entries}==selected, 'Unknown or unsupported template ID'
        existing=json.loads((ROOT/'catalog.json').read_text())
        entries=[item for item in existing['items'] if item['id'] not in selected]+entries
    entries.sort(key=lambda m:(m['status']!='verified',m['family'],m['name'],m['architecture']))
    legacy_path=ROOT/'archive/legacy-downloads.json'
    legacy=json.loads(legacy_path.read_text()) if legacy_path.exists() else []
    payload={'updated':max(m.get('updated','2026-12-06') for m in entries),'utmVersion':'5.0.9','items':entries,'legacyDownloads':legacy}
    (ROOT/'catalog.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'assets/catalog.js').write_text('window.UTM_CATALOG='+json.dumps(payload,ensure_ascii=False)+';\n')
    (ROOT/'downloads/SHA256SUMS.txt').write_text(''.join(m['sha256']+'  '+m['download'].split('/')[-1]+'\n' for m in entries+legacy if m.get('download')))
    print('Built',sum(bool(m.get('download')) for m in entries),'downloads;',len(entries),'catalog entries')

if __name__=='__main__':
    main()
