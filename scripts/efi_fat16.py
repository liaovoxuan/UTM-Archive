"""Read and scrub a GPT/FAT16 EFI volume without mounting or executing it."""
import hashlib
import struct


class EfiFat16:
    def __init__(self, raw):
        self.raw = raw
        assert raw[512:520] == b'EFI PART'
        table, count, size = struct.unpack_from('<QII', raw, 512+72)
        parts = []
        for i in range(count):
            e = raw[table*512+i*size:table*512+(i+1)*size]
            if any(e[:16]):
                parts.append(struct.unpack_from('<QQ', e, 32))
        assert len(parts) == 1, 'Expected only a bootloader partition'
        start, end = parts[0]
        self.off, self.end = start*512, (end+1)*512
        v = raw[self.off:self.off+512]
        self.bps = struct.unpack_from('<H', v, 11)[0]
        self.spc, self.nf = v[13], v[16]
        reserved, self.roots = struct.unpack_from('<H', v, 14)[0], struct.unpack_from('<H', v, 17)[0]
        self.spf = struct.unpack_from('<H', v, 22)[0]
        assert v[54:62] == b'FAT16   ' and self.bps == 512 and self.spc
        self.fat = self.off+reserved*self.bps
        self.root = self.off+(reserved+self.nf*self.spf)*self.bps
        self.data = self.root+((self.roots*32+self.bps-1)//self.bps)*self.bps
        self.clsize = self.bps*self.spc
        self.files = {}
        self.directories = {}
        self._walk(raw[self.root:self.root+self.roots*32], '', [])

    def chain(self, cluster):
        result = []
        while 2 <= cluster < 0xfff8:
            assert cluster not in result, 'FAT cycle'
            result.append(cluster)
            cluster = struct.unpack_from('<H', self.raw, self.fat+cluster*2)[0]
        assert not result or cluster >= 0xfff8
        return result

    def cluster_offset(self, cluster):
        return self.data+(cluster-2)*self.clsize

    def chain_data(self, chain):
        return b''.join(self.raw[self.cluster_offset(c):self.cluster_offset(c)+self.clsize] for c in chain)

    def _walk(self, data, prefix, chain):
        assert prefix not in self.directories, 'Directory cycle'
        entries = []
        self.directories[prefix] = (chain, entries)
        long_names = []
        for i in range(0, len(data), 32):
            e = data[i:i+32]
            if not e or not e[0]:
                break
            if e[0] == 0xe5:
                long_names = []
                continue
            if e[11] == 15:
                long_names.append(e)
                continue
            short = e[:8].decode('ascii').strip()+('.'+e[8:11].decode('ascii').strip() if e[8:11].strip() else '')
            name = (b''.join(x[1:11]+x[14:26]+x[28:32] for x in sorted(long_names,key=lambda x:x[0]&31)).decode('utf-16le').split('\0')[0].rstrip('\uffff') if long_names else short)
            assert '/' not in name and '\\' not in name
            path = prefix+name
            group = b''.join(long_names)+e
            long_names = []
            entries.append((path, group, e[11]))
            if name in ('.','..') or e[11]&8:
                continue
            cluster = struct.unpack_from('<H',e,26)[0]
            allocation = self.chain(cluster)
            contents = self.chain_data(allocation)
            if e[11]&16:
                self._walk(contents,path+'/',allocation)
            else:
                length = struct.unpack_from('<I',e,28)[0]
                assert length <= len(contents)
                self.files[path] = (contents[:length], allocation)

    def manifest(self):
        return [{'path':path,'bytes':len(value[0]),'sha256':hashlib.sha256(value[0]).hexdigest()} for path,value in sorted(self.files.items())]

    def scrub(self):
        """Keep only non-hidden EFI files, with identical contents and boot paths."""
        keep = {path for path in self.files if path.startswith('EFI/') and not any(p.startswith('.') for p in path.split('/'))}
        assert 'EFI/BOOT/BOOTx64.efi' in keep and 'EFI/OC/config.plist' in keep
        active_dirs = {''}
        for path in keep:
            parts = path.split('/')[:-1]
            active_dirs.update('/'.join(parts[:i])+'/' for i in range(1,len(parts)+1))
        out = bytearray(self.raw)
        out[self.data:self.end] = bytes(self.end-self.data)
        out[self.root:self.root+self.roots*32] = bytes(self.roots*32)
        fresh_fat = bytearray(self.spf*self.bps)
        fresh_fat[:4] = self.raw[self.fat:self.fat+4]

        def put(chain, content):
            for index, c in enumerate(chain):
                pos = self.cluster_offset(c)
                chunk = content[index*self.clsize:(index+1)*self.clsize]
                out[pos:pos+len(chunk)] = chunk
                struct.pack_into('<H',fresh_fat,c*2,chain[index+1] if index+1<len(chain) else 0xffff)

        for path in keep:
            contents, chain = self.files[path]
            put(chain,contents)
        for path in active_dirs:
            chain, entries = self.directories[path]
            content = b''.join(group for name,group,attr in entries if name.rsplit('/',1)[-1] in ('.','..') or (attr&8 and path=='') or name in keep or name+'/' in active_dirs)
            if path:
                assert len(content) <= len(chain)*self.clsize
                put(chain,content)
            else:
                assert len(content) <= self.roots*32
                out[self.root:self.root+len(content)] = content
        for i in range(self.nf):
            pos = self.fat+i*self.spf*self.bps
            out[pos:pos+len(fresh_fat)] = fresh_fat
        check = EfiFat16(bytes(out))
        assert set(check.files)==keep
        assert all(check.files[p][0]==self.files[p][0] for p in keep)
        return bytes(out)
