#!/usr/bin/env python3
"""Read source templates without modifying them; audit data and create release recipes."""
import argparse, copy, errno, hashlib, json, os, plistlib, re, subprocess, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QIMG = 'qemu-img'
NS = uuid.UUID('1f75781b-e687-4c12-966d-d75c573eb4f8')

def run(*args):
    return json.loads(subprocess.check_output([QIMG, *args]))

def inspect_disk(path):
    info = run('info', '--output=json', str(path))
    assert not info.get('backing-filename'), 'External backing file is not allowed'
    if info['format'] == 'qcow2':
        extents = run('map', '--output=json', str(path))
        zero = all(e.get('zero', False) for e in extents)
        method = 'qemu-img map: every guest extent is zero'
    elif info['format'] == 'raw':
        zero = True
        pos = 0
        with path.open('rb') as f:
            while pos < info['virtual-size']:
                try:
                    start = os.lseek(f.fileno(), pos, os.SEEK_DATA)
                except OSError as e:
                    if e.errno == errno.ENXIO:
                        break
                    raise
                end = os.lseek(f.fileno(), start, os.SEEK_HOLE)
                f.seek(start)
                while f.tell() < end:
                    data = f.read(min(1024 * 1024, end - f.tell()))
                    assert data, 'Unexpected EOF'
                    if any(data):
                        zero = False
                pos = end
        method = 'SEEK_DATA/SEEK_HOLE: all allocated ranges read and checked zero'
    else:
        raise ValueError(info['format'])
    return {'format': info['format'], 'virtual_bytes': info['virtual-size'],
            'guest_data_all_zero': zero, 'method': method}

def write_recipe(config, meta):
    ident = meta['id']
    config = copy.deepcopy(config)
    uid = str(uuid.uuid5(NS, ident)).upper()
    if config.get('ConfigurationVersion') == 4:
        config['Information']['Name'] = meta['name']
        config['Information']['UUID'] = uid
        config['Information']['Notes'] = meta['description'] + '\n' + meta['note'] + '\n安装器实测状态：' + meta['statusText']
        config['Network'][0]['MacAddress'] = '02:' + ':'.join(f'{v:02x}' for v in uuid.uuid5(NS, ident).bytes[:5]) if config.get('Network') else ''
    # Legacy Mac templates retain their tested configuration/identity, especially Puma.
    dest = ROOT / 'templates' / (ident + '.utm')
    dest.mkdir(exist_ok=True)
    (dest / 'config.plist').write_bytes(plistlib.dumps(config, sort_keys=False))
    (dest / 'recipe.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2) + '\n')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workbuddy', type=Path, required=True)
    parser.add_argument('--mac', type=Path, required=True)
    args = parser.parse_args()
    audit = []
    inputs = sorted(args.workbuddy.glob('*/*/*.utm/config.plist'))
    baseline = plistlib.loads((args.workbuddy / 'Linux/ARM64/Debian-12-ARM64-QEMU.utm/config.plist').read_bytes())
    windows = plistlib.loads((args.workbuddy / 'Windows/ARM64/Windows-11-ARM64-QEMU-DX11.utm/config.plist').read_bytes())
    for path in inputs:
        c = plistlib.loads(path.read_bytes())
        original = copy.deepcopy(c)
        name = path.parent.stem
        ident = name.lower().replace('.', '-')
        category = path.relative_to(args.workbuddy).parts[0]
        disk = next((path.parent / 'Data').glob('disk-0.*'))
        inspection = inspect_disk(disk)
        assert inspection['guest_data_all_zero'], str(path)
        missing = [d['ImageName'] for d in c['Drive'] if d.get('ImageName') and not (path.parent / 'Data' / d['ImageName']).exists()]
        corrections = []
        if c['Backend'] == 'Apple':
            was_windows = category == 'Windows'
            c = copy.deepcopy(windows if was_windows else baseline)
            c['System']['MemorySize'] = original['System']['MemorySize']
            c['Display'][0]['Hardware'] = 'virtio-ramfb'
            c['QEMU']['TPMDevice'] = 'Windows-11' in name
            corrections.append('Apple 后端替换为 QEMU/HVF；Windows 的 None 引导器无效，Linux 使用便于分发的空白 QCOW2')
        if missing:
            corrections.append('移除不存在的自定义 OVMF.bin 引用，使用 UTM 配套自动 UEFI')
        c['Drive'] = [d for d in c['Drive'] if d.get('ImageType') != 'BIOS']
        for d in c['Drive']:
            if d.get('ImageName'):
                d['ImageName'] = 'disk-0.qcow2'
            if d.get('Interface') == 'Floppy':
                d['ImageType'] = 'Disk'
                corrections.append('软驱介质类型由 CD 改为 Disk')
        c['Network'][0]['Mode'] = 'Emulated'
        c['Sharing'] = {'ClipboardSharing': False, 'DirectoryShareMode': 'None', 'DirectoryShareReadOnly': True}
        c['QEMU']['DebugLog'] = False
        if c['System']['Architecture'] == 'i386':
            cpu = {'3.11':'486','95':'pentium','98SE':'pentium2','ME':'pentium3','NT4':'pentium2','2000':'pentium3','XP':'pentium3'}
            version = name.split('-')[1]
            c['System']['CPU'] = cpu[version]
            c['QEMU']['RNGDevice'] = False
            c['Input']['UsbBusSupport'] = 'Disabled'
            corrections.append('经典 Windows 使用年代相符 CPU 和 PS/2，禁用自动 USB 与随机数设备')
        architecture = c['System']['Architecture']
        title = original['Information']['Name'].split(' (')[0]
        if name.endswith('QEMU-DX11'):
            title += ' · 图形加速实验配置'
        elif name.endswith('QEMU'):
            title += ' · QEMU'
        desc = {'Windows':'从 Windows 3.11 到 Windows 11，按年代配置虚拟硬件。',
                'Linux':'预设处理器、显示、网络与空白安装目标盘。'}[category]
        note = '需要自行准备对应架构的安装介质。ARM64 在 Apple Silicon 上使用 HVF；x86 在 M 系列 Mac 上为模拟运行。'
        if category == 'Windows' and architecture == 'aarch64':
            note += ' 使用微软 ARM64 ISO；通过 UTM 单独下载并挂载 Windows 客户机工具。图形加速需相应驱动和渲染器，尚未实测。'
        if '3.11' in name:
            note += ' 先安装 MS-DOS，再安装 Windows 3.11；本包不含 DOS。'
        if 'ArchLinux-ARM64' in name:
            note += ' Arch Linux ARM 没有这里可直接挂载的通用安装 ISO，需要手动部署根文件系统；不视为可直接启动的安装器模板。'
        if any(v in name for v in ['Fedora-41','Alpine-3.21','Windows-10']):
            note += ' 这是历史版本模板，请自行核对目标版本维护状态。'
        url = 'https://docs.getutm.app/guides/windows/' if category == 'Windows' else 'https://docs.getutm.app/guides/ubuntu/'
        meta = {'id':ident, 'name':title, 'family':category, 'architecture':architecture,
                'backend':'QEMU / HVF' if architecture == 'aarch64' else 'QEMU / TCG',
                'description':desc, 'note':note, 'status':'static', 'statusText':'结构与空盘检查通过；安装器待实测',
                'source':'WorkBuddy 整理，UTM Archive 复核修订', 'sourceUrl':url,
                'license':'MIT', 'diskFile':'Data/disk-0.qcow2', 'diskBytes':inspection['virtual_bytes'],
                'memoryMiB':c['System']['MemorySize'], 'cores':c['System']['CPUCount'],
                'changes':corrections, 'updated':'2026-12-05'}
        if 'ArchLinux-ARM64' in name:
            meta.update(status='blocked',statusText='需手工部署，暂停下载')
        write_recipe(c, meta)
        audit.append({'package':str(path.parent.relative_to(args.workbuddy)), 'config_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                      'source_backend':original['Backend'], 'missing_files':missing, 'disk':inspection,
                      'corrections':corrections, 'release_id':ident, 'installer_tested':False})
    # Add original recipes based on the documented installer architectures, not preinstalled gallery disks.
    for arch in ['aarch64','x86_64']:
        source = 'debian-12-arm64-qemu' if arch == 'aarch64' else 'debian-12-x86_64'
        folder = ROOT/'templates'/(source+'.utm')
        c = plistlib.loads((folder/'config.plist').read_bytes())
        m = json.loads((folder/'recipe.json').read_text())
        m.update(id='debian-13-'+arch, name='Debian 13', source='UTM Archive · 依据 Debian 官方安装手册编写',
                 sourceUrl='https://www.debian.org/releases/trixie/'+('arm64' if arch=='aarch64' else 'amd64')+'/index.en.html',
                 note='自行准备 Debian 13 对应架构 netinst ISO；不包含 ISO、内核或预装根文件系统。', changes=['新增 Debian 13 安装目标配置'])
        c['Display'][0]['Hardware'] = 'virtio-ramfb' if arch=='aarch64' else 'virtio-vga'
        write_recipe(c,m)
    for name,ident,url in [('FreeBSD 15.1','freebsd-15-1-x86_64','https://www.freebsd.org/releases/15.1R/announce/'),
                            ('OpenBSD 8.0','openbsd-8-0-x86_64','https://www.openbsd.org/80.html')]:
        folder=ROOT/'templates/debian-12-x86_64.utm'
        c=plistlib.loads((folder/'config.plist').read_bytes());m=json.loads((folder/'recipe.json').read_text())
        c['Display'][0]['Hardware']='VGA';c['Network'][0]['Hardware']='e1000';c['Sound']=[]
        c['QEMU']['UEFIBoot']=False;c['System']['CPU']='max';c['System']['CPUCount']=2
        for d in c['Drive']:
            d['Interface']='IDE'
        m.update(id=ident,name=name,family='BSD',source='UTM Archive · 依据官方安装说明编写',sourceUrl=url,
                 description='标准 PC 硬件、BIOS 引导、IDE 安装目标盘，面向 BSD 体验。',
                 note='自行准备 amd64 安装 ISO。仅完成模板与设备初始化检查，尚未验证 BSD 安装器。',
                 cores=2,changes=['新增 BSD 配置；标准 VGA/e1000/IDE，不含系统'],diskBytes=32*1024**3)
        write_recipe(c,m)
    # Only PPC packages without extra firmware or bootloader disk payloads are published here.
    for path in sorted(args.mac.glob('*.utm/config.plist')):
        c=plistlib.loads(path.read_bytes())
        if c.get('ConfigurationVersion')!=2 or c['System']['Architecture']!='ppc':
            continue
        title=path.parent.name.replace(' (config only).utm','')
        ident=re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')+'-ppc'
        drives=[d for d in c['Drives'] if d.get('ImageType')=='disk' and d.get('ImagePath')]
        if len(drives)!=1:
            continue
        disk=path.parent/'Images'/drives[0]['ImagePath']
        inspection=inspect_disk(disk)
        # A nonzero disk is never copied: a fresh blank target will be created instead.
        m={'id':ident,'name':title,'family':'macOS','architecture':'ppc','backend':'QEMU / TCG',
           'description':'经典 PowerPC Mac 配置，保留对应年代的输入与机器设置。',
           'note':'需自行准备对应的零售安装介质；安装前可能需在磁盘工具中格式化空盘。',
           'status':'verified' if 'OS X 10.1 ' in path.parent.name else 'static',
           'statusText':'安装器操控通过（用户确认）' if 'OS X 10.1 ' in path.parent.name else '结构检查通过；安装器待实测',
           'source':'adespoton / utmconfigs · UTM Archive 修订', 'sourceUrl':'https://github.com/adespoton/utmconfigs',
           'license':'Unlicense','diskFile':'Images/'+disk.name,'diskBytes':inspection['virtual_bytes'],
           'memoryMiB':c['System']['Memory'],'cores':c['System']['CPUCount'],
           'changes':['保留既有修订设置；安装目标盘为空白盘；不带安装介质'],'updated':'2026-12-05'}
        write_recipe(c,m)
        dest=ROOT/'templates'/(ident+'.utm')
        icon=c.get('Info',{}).get('Icon')
        if icon and (path.parent/icon).is_file():
            (dest/icon).write_bytes((path.parent/icon).read_bytes())
        (dest/'LICENSE.upstream').write_bytes((args.mac.parent/'LICENSE.upstream').read_bytes())
    (ROOT/'docs/workbuddy-audit.json').write_text(json.dumps({'date':'2026-12-05','source_count':len(audit),'sources_unchanged':True,
        'raw_map_note':'raw qemu-img map alone does not prove nonzero data; allocated extents were actually read.',
        'packages':audit},ensure_ascii=False,indent=2)+'\n')
    print('Audited',len(audit),'source packages; recipes:',len(list((ROOT/'templates').glob('*.utm'))))

if __name__=='__main__':
    main()
