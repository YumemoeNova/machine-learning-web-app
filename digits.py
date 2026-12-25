"""Shared inference and evaluation preprocessing. Input is light ink on dark."""
import numpy as np
from PIL import Image


def prepare(image: Image.Image) -> np.ndarray:
    pixels = np.asarray(image.convert("L"), dtype=np.float32)
    # Estimate background from the corners, also accepting black ink on paper.
    background = np.median(pixels[[0, 0, -1, -1], [0, -1, 0, -1]])
    ink = pixels - background if background <= 127 else background - pixels
    peak = ink.max()
    if peak < 35:
        raise ValueError("请先在画布上写一个数字。")
    ink = np.clip(ink * (255 / peak), 0, 255)
    y, x = np.where(ink > 38)
    if len(x) < 6 or max(np.ptp(x), np.ptp(y)) < max(4, min(image.size) * .10):
        raise ValueError("笔迹太小，请把数字写大一些。")
    ink = ink[y.min():y.max()+1, x.min():x.max()+1]
    scale = 20 / max(ink.shape)
    size = tuple(max(1, round(dim * scale)) for dim in ink.shape[::-1])
    small = Image.fromarray(ink.astype("uint8")).resize(size, Image.Resampling.LANCZOS)
    patch = np.asarray(small, dtype=np.float32) / 255
    # Compute the center of mass, keeping all ink inside the final 28 x 28 frame.
    cy, cx = [(axis * patch).sum() / patch.sum() for axis in np.indices(patch.shape)]
    left = int(np.clip(round(13.5 - cx), 0, 28 - size[0]))
    top = int(np.clip(round(13.5 - cy), 0, 28 - size[1]))
    result = np.zeros((28, 28), dtype=np.float32)
    result[top:top+size[1], left:left+size[0]] = patch
    return result
