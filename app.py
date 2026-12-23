import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

import streamlit.components.v1 as components


def show_hurricane_animation(ri_predicted: bool):
    """Render an illustrative animation. Pass the winning model's boolean class."""
    if not isinstance(ri_predicted, bool):
        raise TypeError('Pass a Python bool: True for RI, False for No RI.')
    ri = 'true' if ri_predicted else 'false'
    label = 'Rapid intensification predicted' if ri_predicted else 'No rapid intensification predicted'
    html = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    :root{color-scheme:light dark;--ink:#12304a;--panel:#edf7ff;--line:#9cc9e5;--button:#1267a4;--sea:#187bb5;--sea2:#56b8da}
    @media(prefers-color-scheme:dark){:root{--ink:#e2f3ff;--panel:#102b42;--line:#315978;--button:#176fa9;--sea:#092b50;--sea2:#175782}}
    *{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--ink)}
    .panel{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:14px;overflow:hidden}
    .tag{font-size:11px;letter-spacing:.12em;font-weight:700;text-transform:uppercase}.result{font-size:20px;font-weight:700;margin:5px 0 12px}
    .scene{height:250px;position:relative;overflow:hidden;border-radius:13px;background:radial-gradient(ellipse at 45% 45%,var(--sea2),var(--sea) 75%)}
    .waves{position:absolute;inset:0;width:100%;height:100%;opacity:.22}
    .storm{position:absolute;left:50%;top:50%;width:215px;height:215px;transform:translate(-50%,-50%)}
    .spin{width:100%;height:100%;animation:spin 5s linear infinite;transform-origin:center}
    .grow{width:100%;height:100%;animation:grow 5s ease-in-out forwards;transform-origin:center}
    .eye{opacity:.18;animation:eye 5s ease-in-out forwards}
    .clock{position:absolute;bottom:9px;left:10px;background:#082a49dd;color:white;padding:5px 9px;border-radius:8px;font-size:12px;font-weight:600}
    .progress{height:5px;background:var(--line);border-radius:5px;overflow:hidden;margin:12px 0}.bar{height:100%;background:#2697df;transform-origin:left;animation:progress 5s linear forwards}
    .controls{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}button{border:0;border-radius:9px;background:var(--button);color:white;font:600 14px system-ui;padding:9px 15px;cursor:pointer}button:focus-visible{outline:3px solid #61c5ff;outline-offset:3px}.note{font-size:12px;line-height:1.45;opacity:.85;margin:10px 0 0}
    @keyframes accelerate{from{transform:rotate(0deg)}to{transform:rotate(1440deg)}}
    @keyframes spin{to{transform:rotate(360deg)}}@keyframes grow{from{transform:scale(.82)}to{transform:scale(1.12)}}@keyframes eye{from{opacity:.18}to{opacity:1}}@keyframes progress{from{transform:scaleX(0)}to{transform:scaleX(1)}}
    .ri .spin{animation:accelerate 5s ease-in forwards}.stable .grow{animation:none;transform:scale(.88)}.stable .spin{animation-duration:9s}.stable .eye{animation:none;opacity:.25}
    .finished .spin{animation-play-state:paused}
    @media(prefers-reduced-motion:reduce){.spin,.grow,.eye,.bar{animation:none!important}.bar{transform:scaleX(1)}.ri .grow{transform:scale(1.12)}.ri .eye{opacity:1}}
    </style></head><body><div class="panel __CLASS__" id="panel"><div class="tag">Illustrative ML simulation</div><div class="result">__LABEL__</div>
    <div class="scene"><svg class="waves" viewBox="0 0 500 250" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#c4efff" stroke-width="2"><path d="M0 35 Q25 25 50 35 T100 35 M350 45 Q375 35 400 45 T450 45 M10 170 Q35 160 60 170 T110 170 M360 190 Q385 180 410 190 T460 190 M70 230 Q95 220 120 230 T170 230"/></g></svg>
    <div class="storm"><div class="grow"><svg class="spin" viewBox="0 0 220 220" aria-hidden="true"><defs><linearGradient id="cloud" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#b5d8ed"/></linearGradient></defs>
    <g fill="url(#cloud)" stroke="#e3f4ff" stroke-width="1.2" stroke-linejoin="round">
    <path d="M108 89 C78 78 55 91 42 112 C28 135 33 160 52 180 C19 164 10 131 24 101 C37 72 72 59 100 70 C113 75 121 84 119 95Z"/>
    <path d="M128 105 C139 76 126 53 105 40 C82 26 57 31 37 50 C53 17 86 8 116 22 C145 35 158 70 147 98 C142 111 133 119 122 117Z"/>
    <path d="M112 130 C142 141 165 128 178 107 C192 84 187 59 168 39 C201 55 210 88 196 118 C183 147 148 160 120 149 C107 144 99 135 101 124Z"/>
    <path d="M91 113 C80 142 93 165 114 178 C137 192 162 187 182 168 C166 201 133 210 103 196 C74 183 61 148 72 120 C77 107 86 99 97 101Z"/>
    <circle cx="110" cy="110" r="34"/><circle cx="110" cy="110" r="24" fill="#e8f6ff" stroke="none"/></g>
    <g class="eye"><circle cx="110" cy="110" r="16" fill="#2376a7" stroke="#ffffff" stroke-width="5"/><circle cx="110" cy="110" r="8" fill="#185984"/></g></svg></div></div><div class="clock" id="clock">0 / 24 hours</div></div>
    <div class="progress"><div class="bar"></div></div><div class="controls"><span id="status">24-hour illustration</span><button id="replay" type="button">↻ Replay</button></div>
    <p class="note">This cartoon illustrates the model's classification. It does not predict the storm's exact shape, size, path, or future appearance.</p></div>
    <script>const panel=document.getElementById('panel');let frame;function play(){cancelAnimationFrame(frame);panel.classList.remove('finished');panel.querySelectorAll('.grow,.eye,.bar,.spin').forEach(el=>{el.style.animation='none'});void panel.offsetWidth;panel.querySelectorAll('.grow,.eye,.bar,.spin').forEach(el=>{el.style.animation=''});const start=performance.now();const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;function tick(now){let p=reduced?1:Math.min(1,(now-start)/5000);document.getElementById('clock').textContent=Math.round(p*24)+' / 24 hours';if(p<1)frame=requestAnimationFrame(tick);else panel.classList.add('finished')}frame=requestAnimationFrame(tick)}document.getElementById('replay').addEventListener('click',play);play();</script></body></html>'''
    html = html.replace('__CLASS__', 'ri' if ri_predicted else 'stable').replace('__LABEL__', label)
    components.html(html, height=440, scrolling=False)


st.set_page_config(page_title="Hurricane RI Predictor", layout="wide")
st.title("Hurricane Rapid Intensification Predictor")
st.write("Explore 10 machine learning models using storm and environmental data.")
st.caption("Science fair research demo only. Not an official hurricane forecast.")
@st.cache_resource
def load_models():
    return joblib.load(Path(__file__).with_name("hurricane_ri_models.joblib"))
bundle = load_models()
st.subheader("Storm center location")
st.caption("Enter a place near the storm center. The search converts the place to coordinates for the models. Offshore locations may not be searchable.")
with st.form("storm_location_search"):
    address = st.text_input("Storm center address or place", placeholder="e.g. Grand Isle, Louisiana, USA")
    search = st.form_submit_button("Find storm center")
if search:
    st.session_state.pop("storm_location", None)
    if not address.strip():
        st.warning("Enter a storm center location first.")
    else:
        try:
            params = urlencode({"q": address.strip(), "format": "jsonv2", "limit": 1})
            req = Request("https://nominatim.openstreetmap.org/search?" + params,
                          headers={"User-Agent": "HurricaneScienceFairDemo/1.0"})
            with st.spinner("Finding storm center..."):
                with urlopen(req, timeout=10) as response:
                    matches = json.load(response)
            if matches:
                hit = matches[0]
                st.session_state["storm_location"] = {"name": hit["display_name"], "lat": float(hit["lat"]), "lon": float(hit["lon"]), "query": address.strip()}
            else:
                st.warning("Location not found. Try a nearby coastal place or a more specific name.")
        except (URLError, HTTPError, TimeoutError, ValueError, KeyError, OSError):
            st.warning("Location search is unavailable. Please try again later.")
location = st.session_state.get("storm_location")
# Do not use an old location if the user edits the address without searching again.
if location and address.strip() != location["query"]:
    location = None
if location:
    latitude, longitude = location["lat"], location["lon"]
    st.write("Selected storm center:", location["name"])
    st.caption(f"Model coordinates: {latitude:.4f}, {longitude:.4f}")
    st.map(pd.DataFrame([{"lat": latitude, "lon": longitude}]), zoom=8)
else:
    st.info("Find a storm center before running the prediction.")
st.caption("Search text is sent to OpenStreetMap Nominatim when you click Find storm center. The pin is a selected point, not a storm track.")

st.subheader("Storm data")
a,b = st.columns(2)
with a:
    wind = st.number_input("Wind speed (knots)", min_value=0.0, max_value=250.0, value=80.0)
    pressure = st.number_input("Pressure (hPa)", min_value=800.0, max_value=1100.0, value=970.0)
with b:
    st.caption("Coordinates are filled in automatically from the storm center search.")
st.subheader("Environmental data")
st.caption("Enter values in the same units as the original SHIPS training data.")
a,b,c = st.columns(3)
with a:
    rsst = st.number_input("RSST", value=280.0)
with b:
    shrd = st.number_input("SHRD", value=100.0)
with c:
    rhmd = st.number_input("RHMD", value=70.0)
if st.button("Predict rapid intensification", type="primary", disabled=location is None):
    values = dict(wind=wind, pressure=pressure, latitude=latitude, longitude=longitude, RSST=rsst, SHRD=shrd, RHMD=rhmd)
    rows = []
    winning_name = "Storm + Environment - Logistic Regression"
    winning_prediction = None
    winning_probability = None
    for name, model in bundle["models"].items():
        frame = pd.DataFrame([{c: values[c] for c in model.feature_names_in_}])
        prob = float(model.predict_proba(frame)[0, list(model.classes_).index(1)])
        threshold = bundle["thresholds"][name]
        if name == winning_name:
            winning_prediction = bool(prob >= threshold)
            winning_probability = prob
        group, algorithm = name.split(" - ", 1)
        rows.append({"Data":group, "Algorithm":algorithm, "Prediction":"RI" if prob >= threshold else "No RI", "RI probability":prob, "Threshold":threshold})
    result = pd.DataFrame(rows)
    if winning_prediction is not None:
        st.subheader("Featured model simulation")
        st.write(winning_name)
        st.metric("Estimated RI probability", f"{winning_probability:.1%}")
        st.caption(f"Classification threshold: {bundle['thresholds'][winning_name]:.0%}. This is a model estimate, not a forecast.")
        show_hurricane_animation(winning_prediction)
    st.subheader("Model predictions")
    st.dataframe(result, hide_index=True, use_container_width=True, column_config={"RI probability":st.column_config.NumberColumn(format="percent"), "Threshold":st.column_config.NumberColumn(format="percent")})
    st.caption("RI means wind increases by at least 30 knots in 24 hours. Model probabilities are estimates, not official forecasts.")
