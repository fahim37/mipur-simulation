"""Writer for the .dhk container (see docs/DESIGN.md)."""
import json, struct
import numpy as np
NAMES = {'float32': 'f32', 'int16': 'i16', 'uint8': 'u8', 'int8': 'i8', 'uint16': 'u16', 'uint32': 'u32'}
def write_dhk(path, arrays, meta=None):
    head = dict(meta or {}); head['arrays'] = {}; blobs = []; o = 0
    for k, a in arrays.items():
        a = np.ascontiguousarray(a); b = a.tobytes(); b += b'\0' * (-len(b) % 4)
        head['arrays'][k] = {'t': NAMES[a.dtype.name], 'o': o, 'n': int(a.size)}; blobs.append(b); o += len(b)
    h = json.dumps(head, separators=(',', ':'), ensure_ascii=False).encode('utf8'); h += b' ' * (-len(h) % 4)
    with open(path, 'wb') as f: f.write(b'DHK1' + struct.pack('<I', len(h)) + h + b''.join(blobs))
    return 8 + len(h) + o
