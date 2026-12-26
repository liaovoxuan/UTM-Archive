"""Check this audited Linux 2 ASIF against a native DiskImageKit empty image.

This is deliberately not a general ASIF parser. Unknown layouts fail closed.
Only the header UUID and the matching internal metadata UUID are normalized.
The entire remaining container must match the fresh 128 GiB Apple ASIF image.
"""
import hashlib
import plistlib
import struct

EMPTY_NORMALIZED_SHA256 = 'ee54f9d0cfa3b02ab4962d1422efd1068f6d93ede00d78d3f2ba8c8ad4d09937'


def verify_empty_asif(data, virtual_bytes):
    assert len(data) == 4194304 and data[:4] == b'shdw', 'Unknown ASIF layout'
    assert struct.unpack_from('>Q', data, 48)[0] * struct.unpack_from('>H', data, 68)[0] == virtual_bytes
    normalized = bytearray(data)
    normalized[32:48] = bytes(16)
    start = data.index(b'<?xml')
    end = data.index(b'</plist>', start) + len(b'</plist>')
    metadata = plistlib.loads(data[start:end])
    assert set(metadata) == {'internal metadata', 'user metadata'} and metadata['user metadata'] == {}
    assert set(metadata['internal metadata']) == {'stable uuid'}
    image_uuid = metadata['internal metadata']['stable uuid'].encode('ascii')
    assert len(image_uuid) == 36 and data[start:end].count(image_uuid) == 1
    normalized[start:end] = data[start:end].replace(image_uuid, b'0' * 36)
    assert hashlib.sha256(normalized).hexdigest() == EMPTY_NORMALIZED_SHA256, 'ASIF differs from native empty reference'
    return True
