"""Run against an already started local or Compose deployment."""
from io import BytesIO
import os
import unittest

from PIL import Image, ImageDraw
import requests

BASE = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
client = requests.Session()
client.trust_env = False


def upload(blob, path="/mnist/predict"):
    return client.post(BASE + path, files={"img": ("sample.png", blob, "image/png")}, timeout=6)


def png(image):
    buf = BytesIO()
    image.save(buf, "PNG")
    return buf.getvalue()


class InferenceTest(unittest.TestCase):
    def test_health(self):
        self.assertEqual(client.get(BASE + "/health", timeout=6).json()["models"], ["mnist", "ufo"])

    def test_digit_and_course_alias(self):
        for path, bg, fg, dx in [("/mnist/predict", 0, 255, 0), ("/predict", 255, 0, 65)]:
            image = Image.new("L", (280, 280), bg)
            ImageDraw.Draw(image).line([(25+dx, 34), (158+dx, 34), (68+dx, 190)], fg, width=17)
            res = upload(png(image), path)
            self.assertEqual(res.status_code, 200, res.text)
            data = res.json()
            self.assertEqual(data["result"], 7)
            self.assertEqual(len(data["percent"]), 10)
            self.assertAlmostEqual(sum(data["percent"]), 1., places=5)
            self.assertEqual([len(row) for row in data["preview"]], [28]*28)

    def test_invalid_images(self):
        for payload in [b"broken", png(Image.new("L",(150,150))), png(Image.new("L",(3,5)))]:
            self.assertEqual(upload(payload).status_code, 422)
        self.assertEqual(upload(b"x" * (2*1024**2 + 1)).status_code, 413)

    def test_countries(self):
        for code, lat, lon in [("au",-33.87,151.21), ("ca",43.65,-79.38), ("de",52.52,13.41),
                               ("gb",51.51,-.13), ("us",47.61,-122.33)]:
            payload = {"seconds": 20, "latitude": lat, "longitude": lon}
            res = client.post(BASE + "/ufo/predict", json=payload, timeout=6)
            self.assertEqual(res.status_code, 200, res.text)
            self.assertEqual(res.json()["code"], code)
            self.assertAlmostEqual(sum(res.json()["probabilities"].values()), 1., places=5)

    def test_invalid_records(self):
        valid = dict(seconds=10, latitude=30., longitude=120.)
        for patch in [dict(seconds=0), dict(seconds=61), dict(latitude=91),
                      dict(longitude=-181), dict(unknown="bad")]:
            res = client.post(BASE + "/ufo/predict", json=valid | patch, timeout=6)
            self.assertEqual(res.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
