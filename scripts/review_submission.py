#!/usr/bin/env python3
"""Inspect a contributed ZIP as data. Never extract, execute or import its contents."""
import argparse,json,plistlib,stat,zipfile
from pathlib import Path,PurePosixPath

MAX_TOTAL=8*1024*1024

def inspect(path):
    with zipfile.ZipFile(path) as z:
        files=z.infolist()
        if len(files)>100 or sum(f.file_size for f in files)>MAX_TOTAL:
            raise ValueError('投稿应是小型纯配置包：最多 100 项，解压后总大小不超过 8 MiB。')
        configurations=[];seen=set()
        for f in files:
            p=PurePosixPath(f.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in f.filename or f.filename in seen:
                raise ValueError('不安全或重复的文件路径：'+f.filename)
            seen.add(f.filename)
            if stat.S_ISLNK(f.external_attr>>16):raise ValueError('不能包含符号链接')
            if f.is_dir():continue
            name=p.name;ext=p.suffix.lower();data=z.read(f)
            if name=='config.plist':
                configurations.append((f.filename,plistlib.loads(data)))
            elif ext=='.png' and data.startswith(b'\x89PNG\r\n\x1a\n'):pass
            elif ext=='.icns' and data.startswith(b'icns'):pass
            elif name.upper().startswith(('README','LICENSE','LICENCE','COPYING','NOTICE')) and ext in ['','.txt','.md','.upstream']:
                data.decode('utf-8-sig')
            else:
                raise ValueError('仅允许配置、说明、许可和 PNG/ICNS 图标；请移除：'+f.filename)
        if len(configurations)!=1:raise ValueError('ZIP 必须包含且只包含一个 config.plist')
        name,c=configurations[0]
        if not isinstance(c,dict) or c.get('ConfigurationVersion') not in [2,4]:raise ValueError('目前检查器只支持 UTM 配置格式 v2 / v4')
        v=c['ConfigurationVersion'];system=c.get('System',{})
        if not isinstance(system,dict) or not system.get('Architecture'):raise ValueError('缺少 System.Architecture')
        if v==4 and c.get('Backend') not in ['QEMU','Apple']:raise ValueError('无效的后端')
        def strings(x):
            if isinstance(x,str):yield x
            elif isinstance(x,dict):
                for key,val in x.items():
                    if 'bookmark' in key.lower() and val:raise ValueError('请移除宿主文件授权书签：'+key)
                    yield from strings(val)
            elif isinstance(x,list):
                for val in x:yield from strings(val)
        for value in strings(c):
            if any(marker in value for marker in ['/Users/','/Volumes/','/home/','/private/','file:///']):
                raise ValueError('配置中包含宿主绝对路径，请先脱敏')
        targets=[]
        for d in c.get('Drive',c.get('Drives',[])):
            ref=d.get('ImageName',d.get('ImagePath'))
            if ref:
                if PurePosixPath(ref).name!=ref or '\\' in ref:raise ValueError('镜像引用必须是包内文件名')
                targets.append({'name':ref,'type':d.get('ImageType'),'interface':d.get('Interface',d.get('InterfaceType'))})
        return {'content_check':'passed','configuration':name,'format':v,'backend':c.get('Backend','QEMU (legacy)'),
                'architecture':system['Architecture'],'referenced_files_to_prepare':targets,
                'installer_acceptance':'not performed','publish_automatically':False,
                'next_step':'维护者确认来源与硬件参数，重新创建空白目标盘，再在独立副本中实测。'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('archive',type=Path);parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    try:result=inspect(args.archive)
    except (ValueError,OSError,zipfile.BadZipFile,RuntimeError,plistlib.InvalidFileException,UnicodeDecodeError) as e:
        result={'content_check':'rejected','reason':str(e),'publish_automatically':False}
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.report:args.report.write_text(text)
    print(text,end='')
    raise SystemExit(0 if result['content_check']=='passed' else 1)

if __name__=='__main__':main()
