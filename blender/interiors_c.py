"""Interiors and facades of machiya_c 3-6 and storehouse_a 1-6 -> public/models/interiors_c.glb. Everything is original.
blender -b --factory-startup -P blender/interiors_c.py -- [--out <dir>] [--only name,name] [--pack]
Without --out the file is published. --only rebuilds those names and takes the others from the cache; a name that was never built is always built. --pack only packs the cache.
Parts: interiors_c_tex (painted atlas), interiors_c_kit (props), interiors_c_machiya / _kura (rooms), interiors_c_facade."""
import json, os, struct, sys, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, arch_houses_out as O
import interiors_c_tex as X, interiors_c_kit as I, interiors_c_machiya as M, interiors_c_kura as Q, interiors_c_facade as FA
NAME = 'interiors_c'; FILES = ['interiors_c_' + p for p in ('kit', 'machiya', 'kura', 'facade')]; ROOMS = {**M.ROOMS, **Q.ROOMS, **FA.ROOMS}


def inject(src, dst, webp):
    """O.finish() writes no images: puts the painted atlas into the material cloth_c of the finished file"""
    b = open(src, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); blob = bytearray(b[28 + n:]); blob += b'\0' * (-len(blob) % 4); j['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(webp))); blob += webp + b'\0' * (-len(webp) % 4); j['buffers'][0]['byteLength'] = len(blob)
    j['images'] = [dict(name=I.ATL, mimeType='image/webp', bufferView=len(j['bufferViews']) - 1)]; j['samplers'] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]; j['textures'] = [dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=0)))]
    for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted({*j.get(k, []), 'EXT_texture_webp'})
    m = next(m for m in j['materials'] if m['name'] == I.ATL); m['pbrMetallicRoughness'] = dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.82)
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); open(dst + '.tmp', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(blob)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); os.replace(dst + '.tmp', dst); print(f'[interiors_c] {dst} {os.path.getsize(dst) / 1e6:.2f} MB')


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = lambda k: a[a.index(k) + 1] if k in a else None; out = opt('--out') or C.MODELS; only = (opt('--only') or '').split(',') if opt('--only') else None
    webp, _ = X.webp(); C.MODELS = tempfile.mkdtemp(); print(f'[atlas] {len(webp) / 1e6:.2f} MB')
    O.dress(NAME, ROOMS, files=FILES, only=['-'] if '--pack' in a else only); inject(os.path.join(C.MODELS, NAME + '.glb'), os.path.join(out, NAME + '.glb'), webp)
