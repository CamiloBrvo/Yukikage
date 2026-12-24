"""Close range skin of the rocks. LOD0 wears cliff_face or basalt_face (rocks_faces.py: cut from the rock of the ground, 341 px/m), so that a wall and the ground it stands in
are the same stone; what the sculpt knows (occlusion, seams, wash, tone of every column, worn edges) becomes the corner colour. LOD1 and LOD2 keep the baked atlas,
brought to the mean colour of rock_a, so that the change of model does not show."""
import numpy as np
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-6) ** (1 / 2.4) - .055)
# asset: (brightness against the ground, contrast of the baked tones, share of their own hue)
face = lambda n: 'basalt_face' if n.startswith('basalt') else 'cliff_face'
SKIN = dict(basalt_wall_a=(.88, 1.25, .45), basalt_wall_b=(.88, 1.25, .45), basalt_stub_a=(.88, 1.25, .45), cliff_a=(1., .92, .5), cliff_b=(1., .92, .5), cliff_c=(1., .92, .5), cliff_d=(1., .92, .5), gorge_wall_a=(1., .92, .5), arch_a=(1., .92, .5), cave_a=(1.45, .75, .4),
            rock_b=(1., .92, .5), rock_d=(1., .92, .5), boulder_giant_a=(1.05, 1., .5), scree_a=(1., .9, .5), scree_b=(1., .9, .5), rock_a=(1.35, .9, .5), rock_c=(1.35, .9, .5), boulder_river_a=(1.05, .95, .5))


def means(L):
    """typical colour of a baked block, without the borders and the black joints"""
    q = L.reshape(-1, 3); l = q.mean(1); a, b = np.percentile(l, (25, 90)); return q[(l > a) & (l < b)].mean(0)


def relative(L, m, name, ground=1.):
    """linear baked colour -> factor on rock_a"""
    k, c, h = SKIN[name]; r = np.maximum(L, 1e-4) / m; l = (r @ np.array([.3, .6, .1], r.dtype))[..., None]; return k * l ** c * (1 + h * (r / l - 1))


def corners(col, P, T, N, uv1):
    """corner colours of LOD0 (T, 3, 3) over the mean of the skin (relative(c, 1, name) makes factors on its face of them). col: the baked skin, uv1: its place. corners that share position and normal share the colour: hard edges stay hard"""
    L = lin(col.astype(np.float32) / 255); m = means(L); H, W = L.shape[:2]; uv1 = uv1.astype(np.float64); S = np.zeros((len(T), 3, 3))
    B = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6.; W3 = np.stack([np.maximum(B[:, i] - .25, 0) for i in range(3)], 1); W3 /= W3.sum(0)
    for b, w in zip(B, W3): q = (uv1 * b[None, :, None]).sum(1); c = L[np.clip((q[:, 1] * H).astype(int), 0, H - 1), np.clip((q[:, 0] * W).astype(int), 0, W - 1)]; S += c[:, None] * w[None, :, None]
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; ar = np.repeat(np.linalg.norm(np.cross(e1, e2), axis=1) + 1e-6, 3); key = np.concatenate([T.reshape(-1, 1), np.round(N.reshape(-1, 3) * 12).astype(np.int64)], 1); _, i = np.unique(key, axis=0, return_inverse=True); i = i.ravel(); s = S.reshape(-1, 3); w = np.bincount(i, ar); g = np.stack([np.bincount(i, s[:, a] * ar) for a in range(3)], 1) / w[:, None]
    return (g[i] / m).reshape(-1, 3, 3)


def atlas(col, name, ground):
    """baked block in the colours of the ground rock"""
    if name not in SKIN: return col
    L = lin(col.astype(np.float32) / 255); return (np.clip(srgb(relative(L, means(L), name) * ground), 0, 1) * 255 + .5).astype(np.uint8)
