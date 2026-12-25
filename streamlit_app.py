"""Streamlit client. Pass -- --direct for the pre-HTTP classroom demo."""
from io import BytesIO
import os
import sys

import altair as alt
import numpy as np
from PIL import Image
import requests
import streamlit as st
from streamlit_drawable_canvas import st_canvas

st.set_page_config(page_title="预测实验室 · MNIST & UFO", page_icon=":material/science:")
DIRECT = "--direct" in sys.argv
API = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
NAMES = {"au": "澳大利亚", "ca": "加拿大", "de": "德国", "gb": "英国", "us": "美国"}
EXAMPLES = {"伦敦": (51.51, -.13), "多伦多": (43.65, -79.38), "柏林": (52.52, 13.41),
            "悉尼": (-33.87, 151.21), "西雅图": (47.61, -122.33)}


def predict(path, *, image=None, record=None):
    try:
        if DIRECT:
            from inference import predict_country, predict_digit
            return predict_digit(image) if image is not None else predict_country(**record)
        with requests.Session() as client:
            client.trust_env = False
            files = {"img": ("canvas.png", image, "image/png")} if image is not None else None
            res = client.post(API + path, files=files, json=record, timeout=6)
            if res.status_code in (413, 422):
                detail = res.json()["detail"]
                raise ValueError(detail if isinstance(detail, str) else "请检查时长与坐标范围。")
            res.raise_for_status()
            return res.json()
    except requests.RequestException:
        st.error("无法连接预测服务，请检查 FastAPI 是否正在运行。")
    except ValueError as exc:
        st.warning(str(exc))
    return None


def distribution(labels, values, height):
    data = [{"类别": label, "得分": value} for label, value in zip(labels, values, strict=True)]
    base = alt.Chart(alt.Data(values=data)).encode(
        y=alt.Y("类别:N", sort=labels, title=None, axis=alt.Axis(labelFontSize=13, ticks=False, domain=False)),
        x=alt.X("得分:Q", scale=alt.Scale(domain=[0, 1.32]), axis=None),
        tooltip=["类别:N", alt.Tooltip("得分:Q", format=".2%")])
    bars = base.mark_bar(cornerRadiusEnd=4, size=13).encode(
        color=alt.condition(alt.datum["得分"] == max(values), alt.value("#08695f"), alt.value("#9bbeb8")))
    labels_layer = base.mark_text(align="left", dx=6, fontSize=12).encode(text=alt.Text("得分:Q", format=".1%"))
    st.altair_chart((bars + labels_layer).properties(height=height).configure_view(stroke=None),
                    width="stretch", on_select="ignore")


def digit_panel():
    st.subheader("手写数字识别", anchor=False)
    st.caption("在深色画布上写一个 0–9 的数字。每次抬笔后自动识别，可用下方工具撤销、重做或清空。")
    left, right = st.columns([1, 1.06], gap="medium")
    with left:
        canvas = st_canvas(stroke_width=18, stroke_color="#ffffff", background_color="#122136",
                           height=280, width=280, drawing_mode="freedraw", update_streamlit=True,
                           display_toolbar=True, key="digits")
        drawn = canvas.image_data is not None and (canvas.json_data or {}).get("objects")
        retry = st.button("重新识别", icon=":material/refresh:", disabled=not drawn, width=280)
    with right.container(border=True):
        if not drawn:
            st.session_state.pop("digit", None)
            st.metric("识别结果", "等待书写")
            st.caption("写完后，这里会显示模型看到的 28 × 28 图像和十个数字的得分。")
            return
        stream = BytesIO()
        Image.fromarray(canvas.image_data.astype("uint8")).save(stream, "PNG")
        blob = stream.getvalue()
        if retry or st.session_state.get("digit", (None,))[0] != blob:
            st.session_state.digit = blob, predict("/mnist/predict", image=blob)
        result = st.session_state.digit[1]
        if result:
            winner = result["result"]
            score = result["percent"][winner]
            summary, thumb = st.columns([2, 1])
            summary.metric("识别结果", str(winner))
            preview = Image.fromarray(np.array(result["preview"], dtype=np.uint8))
            thumb.image(preview.resize((72, 72), Image.Resampling.NEAREST), caption="28 × 28")
            if score < .8:
                st.caption("有多个可能的数字，试试写得更大、更清楚。")
            distribution(list("0123456789"), result["percent"], 236)


def select_city():
    if st.session_state.get("city"):
        st.session_state.lat, st.session_state.lon = EXAMPLES[st.session_state.city]


def ufo_panel():
    st.subheader("UFO 目击地预测", anchor=False)
    st.caption("输入目击持续时间和坐标，估计报告来自哪个国家。可选择城市示例，再自行修改。")
    st.pills("示例坐标", list(EXAMPLES), key="city", on_change=select_city,
             label_visibility="collapsed")
    st.session_state.setdefault("lat", 51.51)
    st.session_state.setdefault("lon", -.13)
    left, right = st.columns(2, gap="medium")
    with left:
        seconds = st.number_input("持续时间（秒）", 1., 60., 20., 1., format="%.1f")
        lat = st.number_input("纬度（南纬为负）", -90., 90., key="lat", step=.01, format="%.5f")
        lon = st.number_input("经度（西经为负）", -180., 180., key="lon", step=.01, format="%.5f")
        submit = st.button("预测国家", type="primary", width="stretch")
    record = dict(seconds=seconds, latitude=lat, longitude=lon)
    with right.container(border=True):
        if submit:
            st.session_state.ufo = record, predict("/ufo/predict", record=record)
        old, result = st.session_state.get("ufo", (None, None))
        if old != record:
            st.metric("预测国家", "等待预测")
            st.caption("点击「预测国家」查看五个候选国家的得分。")
        elif result:
            code = result["code"]
            st.metric("预测国家", f"{NAMES[code]} · {code.upper()}")
            distribution(list(NAMES.values()), [result["probabilities"][k] for k in NAMES], 155)
    st.caption("模型只认识澳大利亚、加拿大、德国、英国和美国。其他地区也会被分到其中一类。得分不代表目击事件的真实性。")


st.caption("LOCAL ML   /   本地预测实验室")
digits, sightings = st.tabs(["手写数字 · MNIST", "目击报告 · UFO"])
with digits:
    digit_panel()
with sightings:
    ufo_panel()
st.caption("直接读取本地模型" if DIRECT else "Streamlit   →   FastAPI / Uvicorn   →   ONNX Runtime")
