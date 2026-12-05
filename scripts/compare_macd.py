#!/usr/bin/env python3
"""Read working MacD configs; optionally align release configs without copying VM data."""
import argparse,copy,hashlib,json,os,plistlib,subprocess,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REFERENCES=[
 ('windows-3-11-i386','UTM/Windows 3.11.utm','Windows 3.11 i386',['Windows 3.11']),
 ('windows-98se-i386','UTM/Windows 98.utm','Windows 98 i386',['Windows 98']),
 ('windows-10-x86_64','UTM/Windows.utm','Windows x86_64',['用户此前确认的 Windows 10 x86_64']),
 ('windows-11-arm64-qemu-dx11','Windows 11（DX 11）.utm','Windows 11 ARM64 图形加速',['Windows 11 ARM64 图形加速配置']),
 ('linux-generic-aarch64','UTM/Linux.utm','Debian ARM64 QEMU',['本机 Debian ARM64 配置；不延伸为其他发行版均已实测']),
 ('mac-os-9-2-2-ppc','Mac OS 9.2.2.utm','Mac OS 9.2.2 PowerPC',['Mac OS 9.2.2'])]
EXCLUDED=['虚拟机 UUID、MAC 地址、设备 Identifier、名称、图标与说明',
          '实际系统盘内容、盘文件名和宿主存储路径',
          '安装介质挂载、现有 NVRAM / TPM / 保存状态和窗口状态']

def sha(data):return hashlib.sha256(data).hexdigest()
def source_sizes(config,folder):
    sizes={}
    for i,d in enumerate(config['Drive']):
        if d.get('ImageType')=='Disk' and d.get('Interface')!='Floppy':
            name=d.get('ImageName')
            if not name or Path(name).name!=name:raise ValueError('Expected package-local installed target')
            # qemu-img info is read-only. No data extraction, conversion, mount or VM start.
            info=json.loads(subprocess.check_output(['qemu-img','info','--force-share','--output=json',str(folder/'Data'/name)]))
            sizes[i]=info['virtual-size']
    if len(sizes)!=1:raise ValueError('Expected one target disk')
    return sizes

def fingerprint(config,sizes):
    c=copy.deepcopy(config)
    if c.get('ConfigurationVersion')!=4:
        # Do not guess old-version default migrations as evidence of equality.
        return {'format':c.get('ConfigurationVersion'),'legacySystem':{k:v for k,v in c.get('System',{}).items() if k!='SystemUUID'}}
    p={k:c[k] for k in ['Backend','ConfigurationVersion','System','QEMU','Input','Display','Sound','Sharing','Serial'] if k in c}
    p['Network']=[{k:v for k,v in d.items() if k!='MacAddress'} for d in c.get('Network',[])]
    p['Drive']=[]
    for i,d in enumerate(c.get('Drive',[])):
        v={k:x for k,x in d.items() if k not in ['Identifier','ImageName','Bookmark']}
        if d.get('ImageType')=='Disk' and d.get('Interface')!='Floppy':v['VirtualSizeBytes']=sizes.get(i)
        p['Drive'].append(v)
    return p

def changes(a,b,prefix=''):
    if isinstance(a,dict) and isinstance(b,dict):
        result=[]
        for key in sorted(a.keys()|b.keys()):result+=changes(a.get(key,'<absent>'),b.get(key,'<absent>'),prefix+'.'+key if prefix else key)
        return result
    if a!=b:return [{'field':prefix,'reference':a,'archive':b}]
    return []

def safe_clone(source,old,meta):
    keys=['Backend','ConfigurationVersion','System','QEMU','Input','Display','Drive','Network','Sound','Sharing','Serial']
    c={k:copy.deepcopy(source[k]) for k in keys if k in source}
    uid=old.get('Information',{}).get('UUID') or old.get('System',{}).get('SystemUUID')
    old_mac=(old.get('Network') or [{}])[0].get('MacAddress') or old.get('Networking',{}).get('NetworkCardMAC')
    c['Information']={'Name':meta['name'],'UUID':uid,'Icon':source['Information'].get('Icon','linux'),'IconCustom':False,
        'Notes':meta['description']+'\n'+meta['note']+'\n'+meta['statusText']}
    if old.get('Information',{}).get('IconCustom') or old.get('Info',{}).get('IconCustom'):
        info=old.get('Information',old.get('Info',{}))
        c['Information']['Icon']=info['Icon'];c['Information']['IconCustom']=True
    for i,d in enumerate(c['Drive']):
        for key in ['ImageName','Bookmark']:d.pop(key,None)
        d['Identifier']=str(uuid.uuid5(uuid.NAMESPACE_URL,'utm-archive/'+meta['id']+'/drive/'+str(i))).upper()
        if d.get('ImageType')=='Disk' and d.get('Interface')!='Floppy':d['ImageName']='disk-0.qcow2'
    for i,n in enumerate(c.get('Network',[])):
        n['MacAddress']=old_mac if i==0 and old_mac else '02:'+':'.join(f'{b:02x}' for b in uuid.uuid5(uuid.NAMESPACE_URL,meta['id']+'/net/'+str(i)).bytes[:5])
    raw=plistlib.dumps(c,sort_keys=False)
    assert b'/Users/' not in raw and b'/Volumes/' not in raw
    return c

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path('/Volumes/MacD'));parser.add_argument('--align',action='store_true')
    args=parser.parse_args();records=[];original_hashes={}
    for ident,relative,alias,coverage in REFERENCES:
        source_folder=args.root/relative;source_path=source_folder/'config.plist';raw=source_path.read_bytes();source=plistlib.loads(raw);original_hashes[source_path]=sha(raw)
        folder=ROOT/'templates'/(ident+'.utm');path=folder/'config.plist';old=plistlib.loads(path.read_bytes());meta=json.loads((folder/'recipe.json').read_text())
        disk_sizes=source_sizes(source,source_folder)
        source_profile=fingerprint(source,disk_sizes)
        old_sizes={i:meta['diskBytes'] for i,d in enumerate(old.get('Drive',[])) if d.get('ImageType')=='Disk' and d.get('Interface')!='Floppy'}
        before=changes(source_profile,fingerprint(old,old_sizes))
        if args.align:
            meta.setdefault('previousValidation',meta.get('validation',{'statusText':meta['statusText']}))
            meta.update(memoryMiB=source['System']['MemorySize'],cores=source['System']['CPUCount'],diskBytes=next(iter(disk_sizes.values())),
                diskFile='Data/disk-0.qcow2',backend='QEMU / HVF' if source['QEMU']['Hypervisor'] else 'QEMU / TCG',
                status='verified',statusText='已验证（本机可用配置对照）',configurationVersion=4,
                validation={'method':'working-local-config-match','date':'2026-12-05','user_authorized':True,'reference':alias,'coverage':coverage,'guest_boot_retested':False})
            if meta['family']=='Linux':
                meta['note']='硬件与启动设置对齐本机已可用的 Debian ARM64 QEMU 实例（8 GiB 内存、VirtIO GL 显示、VirtIO 磁盘）。验证覆盖 Debian 实例的配置对照，其他发行版未逐一实测。选择对应架构的 UEFI / VirtIO 安装 ISO；Arch Linux ARM 等无通用安装 ISO 的系统需手工部署。'
            else:
                meta['note']+=' 本次硬件、启动顺序、网络和输入设置已按用户授权对齐 MacD 的可用实例；只生成独立空盘，不复制已安装系统或变量状态。'
            meta.setdefault('previousChanges',meta.get('changes',[]));meta['changes']=['按用户授权对齐本机已可用实例的配置参数','独立 UUID / MAC / 设备 ID；系统盘与容量分离，容量对齐、内容重新置空','安装介质留空，UEFI 使用 UTM 配套工厂固件，不复制实际 NVRAM / TPM']
            c=safe_clone(source,old,meta)
            path.write_bytes(plistlib.dumps(c,sort_keys=False))
        else:c=old
        current_sizes={i:meta['diskBytes'] for i,d in enumerate(c.get('Drive',[])) if d.get('ImageType')=='Disk' and d.get('Interface')!='Floppy'}
        after=changes(source_profile,fingerprint(c,current_sizes))
        if args.align:
            assert not after,(ident,after)
            meta['referenceComparison']={'result':'matched','report':'docs/macd-comparison.json','reference':alias,'excluded':EXCLUDED,'capacity_matched':True,'guest_boot_retested':False}
            (folder/'recipe.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
        records.append({'id':ident,'reference':alias,'source_config_sha256':sha(raw),'before_differences':before,
                        'after_result':'matched' if not after else 'different','after_differences':after,
                        'hardware_and_boot_profile':source_profile,'validation_coverage':coverage,'guest_boot_retested':False})
    for path,digest in original_hashes.items():assert sha(path.read_bytes())==digest,'Source configuration changed during comparison'
    inventory=[]
    for root,dirs,files in os.walk(args.root):
        dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ['Applications','镜像','SteamLibrary','Android','FlightGear']]
        if root.endswith('.utm'):
            p=Path(root)/'config.plist'
            if p.exists():
                c=plistlib.loads(p.read_bytes());inventory.append({'backend':c.get('Backend','QEMU'),'architecture':c['System']['Architecture']})
            dirs[:]=[]
    report={'date':'2026-12-05','basis':'User confirms working MacD VMs; explicitly authorizes aligning Archive templates and marking matching profiles verified.',
            'local_instances_found':len(inventory),'sources_untouched':True,'installed_disks_copied':False,'excluded_from_equality':EXCLUDED,
            'equality_includes':['backend / architecture / CPU / flags / core count / memory / JIT','QEMU boot options and extra arguments','display / input / sound','ordered drive types, interfaces, interface versions, read-only flags, target capacity','network settings except MAC, sharing modes, serial devices'],
            'unmapped':[{'reference':'Ubuntu / Ubuntu Live / Kali 的三个 Apple 后端实例','reason':'QEMU 模板不能跨后端继承验证；新增 Linux ARM64 Apple 创建包仅参考硬件设置，创建流程与安装器待实测。'},
                        {'reference':'macOS Apple 后端实例','reason':'新增 macOS 12+ Apple 创建包仅参考硬件设置，不复制平台身份；创建流程与各 IPSW 版本待实测，不认证 Intel macOS。'},
                        {'reference':'名称仅为 Mac OS 的 PowerPC 实例','reason':'配置未标明系统版本，不能据此把多个 Mac OS X 版本标为已验证。'}],
            'comparisons':records}
    (ROOT/'docs/macd-comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Working instances:',len(inventory),'compared:',len(records),'matched:',sum(x['after_result']=='matched' for x in records),'source configs unchanged.')

if __name__=='__main__':main()
