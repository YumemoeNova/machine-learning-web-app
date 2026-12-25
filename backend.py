"""Local FastAPI inference service for both Streamlit experiments."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, ConfigDict, Field

from inference import predict_country, predict_digit, session


@asynccontextmanager
async def lifespan(app):
    for model in ("mnist", "ufo"):
        session(model)
    yield
    session.cache_clear()


app = FastAPI(title="MNIST & UFO · Local inference", version="1.0", lifespan=lifespan)


@app.get("/")
@app.get("/health")
def health():
    return {"ok": True, "models": ["mnist", "ufo"]}


@app.post("/predict", tags=["MNIST"], summary="Course-compatible upload")
@app.post("/mnist/predict", tags=["MNIST"])
def mnist(img: UploadFile):
    """Use form field img. Returns a digit, scores for 0–9 and a 28×28 preview."""
    limit = 2 * 1024 * 1024
    data = img.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "图片超过 2 MiB。")
    try:
        return predict_digit(data)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


class Sighting(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    seconds: float = Field(ge=1, le=60, examples=[20])
    latitude: float = Field(ge=-90, le=90, examples=[51.51])
    longitude: float = Field(ge=-180, le=180, examples=[-0.13])


@app.post("/ufo/predict", tags=["UFO"])
def ufo(sighting: Sighting):
    """Estimate the report country among AU, CA, DE, GB and US."""
    return predict_country(**sighting.model_dump())
