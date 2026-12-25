"""The notebook demo and the HTTP server share exactly the same CPU path."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from digits import prepare

MODELS = Path(__file__).resolve().parent / "models"
COUNTRIES = {"au": "Australia", "ca": "Canada", "de": "Germany", "gb": "UK", "us": "US"}


@lru_cache(maxsize=2)
def session(name):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    return ort.InferenceSession(str(MODELS / f"{name}.onnx"), opts, providers=["CPUExecutionProvider"])


def predict_digit(blob: bytes):
    try:
        with Image.open(BytesIO(blob), formats=["PNG", "JPEG"]) as img:
            if max(img.size) > 2048 or min(img.size) < 8:
                raise ValueError("图片宽高须在 8 到 2048 像素之间。")
            if img.has_transparency_data:
                rgba = img.convert("RGBA")
                bg = Image.new("RGBA", img.size, "black")
                img = Image.alpha_composite(bg, rgba)
            patch = prepare(img)
    except (Image.DecompressionBombError, OSError, SyntaxError) as exc:
        raise ValueError("请上传完整的 PNG 或 JPEG 图片。") from exc
    logits = session("mnist").run(None, {"image": patch[None, None]})[0][0]
    weights = np.exp(logits - logits.max())
    scores = weights / weights.sum()
    return {"result": int(scores.argmax()), "percent": scores.tolist(),
            "preview": np.rint(patch * 255).astype("uint8").tolist()}


def predict_country(seconds: float, latitude: float, longitude: float):
    engine = session("ufo")
    features = np.asarray([[seconds, latitude, longitude]], dtype=np.float32)
    labels, scores = engine.run(None, {engine.get_inputs()[0].name: features})
    code = labels[0]
    return {"country": COUNTRIES[code], "code": code,
            "probabilities": dict(zip(COUNTRIES, scores[0].tolist(), strict=True))}
