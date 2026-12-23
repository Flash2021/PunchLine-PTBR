"""Palavras giradas nas texturas (menu do título): mede o ângulo e desgira/regira o recorte."""
import numpy as np
from PIL import Image

def _proj(a, ang):
    r = np.asarray(Image.fromarray(a).rotate(ang, Image.BILINEAR, expand=True), np.float32)
    p = (r > 128).sum(1).astype(np.float32)
    return float((p ** 2).sum())

def angulo(rgba, lo=-40, hi=40):
    """ângulo (graus, convenção do PIL) que deixa a palavra na horizontal"""
    a = np.asarray(rgba)[..., 3]
    best = max(np.arange(lo, hi + 0.01, 1.0), key=lambda g: _proj(a, g))
    fino = np.arange(best - 1, best + 1.01, 0.1)
    return float(max(fino, key=lambda g: _proj(a, g)))

def desgira(rgba, ang, pad=40):
    """devolve o recorte RGBA desgirado (com margem) — alfa pré-multiplicado para não sujar a borda"""
    A = np.asarray(rgba).astype(np.float32); al = A[..., 3:4] / 255
    pm = np.concatenate([A[..., :3] * al, A[..., 3:4]], -1)
    pm = np.pad(pm, ((pad, pad), (pad, pad), (0, 0)))
    ch = [np.asarray(Image.fromarray(pm[..., c], 'F').rotate(ang, Image.BICUBIC, expand=True)) for c in range(4)]
    o = np.stack(ch, -1); a = np.clip(o[..., 3:4], 0, 255)
    rgb = np.where(a > 0, o[..., :3] / np.maximum(a / 255, 1e-6), 0)
    return np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8)
