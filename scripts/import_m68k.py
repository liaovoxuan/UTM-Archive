#!/usr/bin/env python3
"""Import only settings from user-provided classic Mac sources; never their media."""
import argparse,copy,hashlib,json,plistlib,re,uuid,zipfile
from pathlib import Path
from installation_notes import with_notes
ROOT=Path(__file__).resolve().parents[1]
NS=uuid.UUID('ab5f438f-8780-44bd-b838-d6b8bb7dd864')
DESCRIPTION='经典 m68k / Quadra 800 配置，保留原 CPU、显示和输入；需自备 ROM 与安装介质。'
REQUIREMENT='需自备 Quadra 800 ROM 与对应版本的 m68k 安装介质；下载不含 ROM、安装镜像或预装系统。'
NOTE='解压后双击 .utm 导入 UTM 4.6.3+。先为 BIOS 槽选择自备 Quadra 800 ROM，再向 SCSI 光驱或安装硬盘槽挂载匹配版本的启动介质；保留 1 GiB 新建空盘和全新 PRAM。安装器中初始化空盘为 HFS / Apple 分区图，完成安装并关机后清除安装介质挂载，保留 ROM、PRAM 和系统盘。本轮未重跑安装器。'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);args=ap.parse_args()
    audit={'date':'2026-12-26','source':'User-provided adespoton/utmconfigs local copy','sources_untouched':True,'rom_bundled':False,'installer_bundled':False,'original_target_disks_copied':False,'existing_pram_copied':False,'targets_new_and_zero':True,'items':[]}
    ids=[]
    for archive in sorted(args.source.glob('*.utm.zip')):
        with zipfile.ZipFile(archive) as z:
            configs=[n for n in z.namelist() if n.endswith('/config.plist') and not n.startswith('__MACOSX/')]
            if len(configs)!=1:continue
            raw=z.read(configs[0]);original=plistlib.loads(raw)
        if original.get('System',{}).get('Architecture')!='m68k':continue
        title=re.sub(r' \((?:Installer|Config Only)\)$','',original['Information']['Name'])
        ident=re.sub('[^a-z0-9]+','-',title.lower()).strip('-')+'-m68k'
        if title=='System 7.1':
            local=args.source/'System 7.1 (Installer).utm/config.plist'
            if local.is_file():raw=local.read_bytes();original=plistlib.loads(raw)
        dest=ROOT/'templates'/(ident+'.utm');dest.mkdir(exist_ok=False)
        c=copy.deepcopy(original)
        c['Information']={'Name':title,'UUID':str(uuid.uuid5(NS,ident)).upper(),'IconCustom':False}
        original_drives=c['Drive']
        bios=next(copy.deepcopy(d) for d in original_drives if d['ImageType']=='BIOS');bios.pop('ImageName',None)
        pram=next(copy.deepcopy(d) for d in original_drives if d['Interface']=='MTD');pram['ImageName']='pram.bin'
        cd=next(copy.deepcopy(d) for d in original_drives if d['ImageType']=='CD');cd.pop('ImageName',None)
        target=next(copy.deepcopy(d) for d in reversed(original_drives) if d.get('ImageType')=='Disk' and d.get('Interface')=='SCSI');target['ImageName']='disk-0.qcow2'
        installer=copy.deepcopy(target);installer.pop('ImageName',None)
        c['Drive']=[bios,pram,cd,installer,target]
        for i,d in enumerate(c['Drive']):d['Identifier']=str(uuid.uuid5(NS,ident+'/drive/'+str(i))).upper()
        tested=title=='System 7.1'
        m={'id':ident,'name':title,'family':'macOS','architecture':'m68k','backend':'QEMU / TCG',
           'description':DESCRIPTION,'note':NOTE,'status':'verified' if tested else 'static',
           'statusText':'原配置可用（用户确认）；需自备 ROM 与介质' if tested else '结构与空盘检查通过；安装器待实测',
           'source':'adespoton/utmconfigs · 本地来源配置，UTM Archive 整理','sourceUrl':'https://github.com/adespoton/utmconfigs','license':'Unlicense',
           'diskFile':'Data/disk-0.qcow2','diskBytes':1024**3,'memoryMiB':c['System']['MemorySize'],'cores':1,
           'configurationVersion':4,'minimumHost':'UTM 4.6.3+','requirements':[REQUIREMENT],
           'fileDestinations':{'pram.bin':'Data/pram.bin'},
           'changes':['补入遗漏的 m68k 配置，保留原 Quadra 800 CPU、内存、显示和输入设置','保留外部 BIOS、SCSI 光盘和 SCSI 安装硬盘槽；不复制 ROM 或安装介质','重新创建 1 GiB 全零目标盘和 512 字节全零 PRAM；独立虚拟机和驱动器标识','加入分系统中英文安装、HFS 初始化和安装后弹出介质说明'],
           'updated':'2026-12-26'}
        if tested:
            m['validation']={'method':'user-confirmed-local-reference','date':'2026-12-26','guest_boot_retested':False,'coverage':['用户确认本机 System 7.1 原配置已通过测试；分发版需自行挂载 ROM 和安装介质','仅沿用原硬件设置；目标盘和 PRAM 重新置空，未复测清理后的完整安装过程']}
            m['referenceComparison']={'reference':'本机 System 7.1 原配置','report':'docs/m68k-audit.json','source_config_sha256':hashlib.sha256(raw).hexdigest(),'compared':['System','QEMU','Input','Display','Network','Sharing','Sound','Serial'],'excluded':['identity and notes','source ROM and installation media','original target disk and PRAM contents','extra empty installer-disk slot'],'guest_boot_retested':False}
        c=with_notes(c,m)
        (dest/'config.plist').write_bytes(plistlib.dumps(c,sort_keys=False));(dest/'recipe.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
        (dest/'pram.bin').write_bytes(bytes(512));(dest/'LICENSE.upstream').write_bytes((args.source/'LICENSE').read_bytes())
        audit['items'].append({'id':ident,'name':title,'source_archive':archive.name,'source_config_sha256':hashlib.sha256(raw).hexdigest(),'source_user_tested':tested,'hardware_compared':['System','QEMU','Input','Display','Network','Sharing','Sound','Serial'],'original_disk_names_excluded':[d['ImageName'] for d in original_drives if d.get('ImageName')],'empty_target_bytes':1024**3,'pram_bytes':512,'rom_and_installers_supplied_by_user':True,'installer_retested':False})
        ids.append(ident)
    (ROOT/'docs/m68k-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print('Imported',len(ids),'settings-only templates:', ' '.join(ids))

if __name__=='__main__':main()
