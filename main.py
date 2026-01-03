from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
import re

app = FastAPI()
app.mount("/", StaticFiles(directory="static", html=True), name="static")


# -----------------------------
# GPU PİYASA FİYATLARI (ÖRNEK)
# -----------------------------
GPU_MARKET_PRICES = {
    "RTX 3060": 7000,
    "RTX 3060 TI": 8000,
    "RTX 3070": 9000,
    "RTX 3070 TI": 10500,
    "RTX 3080": 12000,
    "RTX 3080 TI": 13500,
    "RTX 3090": 16000,

    "RX 6600": 6000,
    "RX 6600 XT": 6800,
    "RX 6700 XT": 8200,
    "RX 6800": 9500,
    "RX 6800 XT": 11000,
}

# --------------------------------
# GPU METİNDEN MODEL YAKALAMA
# --------------------------------
def parse_gpu(title: str):
    t = title.lower()

    # NVIDIA (rtx yazsa da yazmasa da)
    nvidia = re.search(r'(rtx|gtx)?\s?-?\s?(\d{3,4})\s?(ti|super)?', t)
    if nvidia:
        number = nvidia.group(2)
        suffix = nvidia.group(3)

        model = f"RTX {number}"
        if suffix:
            model += f" {suffix.upper()}"

        if model in GPU_MARKET_PRICES:
            return model

    # AMD
    amd = re.search(r'rx\s?-?\s?(\d{3,4})\s?(xt)?', t)
    if amd:
        number = amd.group(1)
        suffix = amd.group(2)

        model = f"RX {number}"
        if suffix:
            model += f" {suffix.upper()}"

        if model in GPU_MARKET_PRICES:
            return model

    return None

# --------------------------------
# FİYAT ANALİZİ
# --------------------------------
def analyze_price(gpu_model: str, price: int):
    if gpu_model not in GPU_MARKET_PRICES:
        return "❓ Fiyat bilinmiyor"

    market_price = GPU_MARKET_PRICES[gpu_model]

    if price < market_price * 0.85:
        return "🟢 UCUZ"
    elif price > market_price * 1.15:
        return "🔴 PAHALI"
    else:
        return "🟡 NORMAL"

# --------------------------------
# API ENDPOINTS
# --------------------------------
@app.get("/")
def root():
    return {"status": "GPU Price Analyzer API çalışıyor"}

@app.get("/parse-gpu")
def parse_gpu_api(title: str):
    return {
        "input": title,
        "gpu_model": parse_gpu(title)
    }

@app.get("/analyze")
def analyze_listing(title: str, price: int):
    gpu = parse_gpu(title)

    if not gpu:
        return {
            "error": "GPU modeli bulunamadı"
        }

    status = analyze_price(gpu, price)

    return {
        "title": title,
        "gpu": gpu,
        "price": price,
        "analysis": status
    }
def listing_score(title: str, price: int):
    gpu = parse_gpu(title)
    if not gpu:
        return {
            "score": 0,
            "reason": "GPU modeli belirsiz"
        }

    market_price = GPU_MARKET_PRICES.get(gpu)
    if not market_price:
        return {
            "score": 50,
            "reason": "Piyasa verisi yok"
        }

    score = 100

    # Fiyat etkisi
    diff_ratio = price / market_price

    if diff_ratio < 0.7:
        score -= 30
        reason = "Aşırı ucuz, şüpheli"
    elif diff_ratio < 0.85:
        score -= 5
        reason = "Fiyat çok iyi"
    elif diff_ratio > 1.2:
        score -= 25
        reason = "Fiyat pahalı"
    else:
        reason = "Fiyat normal"

    # Başlık kalitesi
    if len(title) < 10:
        score -= 10

    if not any(word in title.lower() for word in ["kutulu", "faturalı", "garantili"]):
        score -= 10

    score = max(score, 0)

    return {
        "gpu": gpu,
        "price": price,
        "score": score,
        "comment": reason
    }
@app.get("/score")
def score_listing(title: str, price: int):
    return listing_score(title, price)
