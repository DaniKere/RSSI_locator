# file: rssi_api_dynamic.py
import asyncio
import numpy as np
from fastapi import FastAPI
from fastapi.responses import JSONResponse, HTMLResponse
from contextlib import asynccontextmanager
import requests, threading, time, re, statistics, json

# --- Globális változók ---
RSSI_VALUES = [999, 999, 999]
RSSI_RAW = [0, 0, 0]           # Nyers adatok
ANCHORS = [(0, 0), (3, 0), (2.5, 3)]
latest_position = {"x": 0, "y": 0, "distances": [0, 0, 0], "rssi": [999, 999, 999], "rssi_raw": [0, 0, 0]}
HISTORY = []           # az utolsó mérések listája (pl. 20 elem)
STOP_FLAG = False

# --- Paraméterek ---
URL = "http://192.168.43.50/disp"
INTERVAL = 2           # másodpercenkénti frissítés
HISTORY_LEN = 5      # hány értéket tartson meg a stabilitás méréséhez
MIN_VALID = 0          # Jel erőssége: 0-100 tartomány
MAX_VALID = 100

def rssi_to_distance(rssi, A=56, n=2):
    """
    Jelerőssségből (0-100) távolságra konvertálás.
    A: referencia érték 1 méternél (alapértelmezés: 56)
    n: útcsillapítás faktor (alapértelmezés: 2)
    
    Képlet: távolság = (A / érték)^(1/n)
    """
    if rssi <= 0 or rssi > 100:
        return 50  # érvénytelen érték
    return (A / rssi) ** (1.0 / n)

def trilateration(p1, p2, p3, r1, r2, r3):
    A = 2 * (p2[0] - p1[0])
    B = 2 * (p2[1] - p1[1])
    C = r1**2 - r2**2 - p1[0]**2 + p2[0]**2 - p1[1]**2 + p2[1]**2
    D = 2 * (p3[0] - p2[0])
    E = 2 * (p3[1] - p2[1])
    F = r2**2 - r3**2 - p2[0]**2 + p3[0]**2 - p2[1]**2 + p3[1]**2
    
    denom = E * A - B * D
    if abs(denom) < 0.0001:
        return 0, 0  # szingularis matrix
    
    x = (C * E - F * B) / denom
    y = (C * D - A * F) / denom
    
    # Negativitás kezelése - abszolút értékek
    x = abs(x)
    y = abs(y)
   
    return x, y
    

def compute_stability_factor():
    """
    A stabilitás mértékét számolja ki: minél nagyobb a szórás, annál erősebb a smoothing.
    0.0 → stabil jel, 1.0 → kaotikus jel
    """
    if len(HISTORY) < 5:
        return 0.5  # induláskor közepes érték
    flat = [v for sublist in HISTORY for v in sublist if v != 999]
    if not flat:
        return 0.5
    stdev = statistics.pstdev(flat)
    # Szórás alapján skálázzuk 0–1 közé (pl. 0..10 dB → 0–1)
    return min(stdev / 10.0, 1.0)


def smooth_values(old, new, dynamic_factor):
    """
    Dinamikus smoothing: a változások mértékétől függően tompítja a frissítést.
    - dynamic_factor: 0 = stabil (gyors követés)
                      1 = instabil (erős szűrés)
    """
    filtered = []
    # Alap smooth erősség (min. 0.1, max. 0.9)
    alpha = 0.1 + 0.8 * dynamic_factor

    for i in range(len(new)):
        n = new[i]
        o = old[i]

        # Hibás értékek kiszűrése
        if n == 0 or n < MIN_VALID or n > MAX_VALID:
            filtered.append(o)
            continue

        # Első érvényes érték
        if o == 999:
            filtered.append(n)
            continue

        # Súlyozott mozgóátlag jellegű szűrés
        val = int(o + (n - o) * (1 - alpha))
        filtered.append(val)

    return filtered


def fetch_rssi_loop():
    """Háttérfolyamat: folyamatos RSSI lekérés és dinamikus szűrés"""
    global RSSI_VALUES, RSSI_RAW, STOP_FLAG, HISTORY, latest_position

    while not STOP_FLAG:
        try:
            resp = requests.get(URL, timeout=5)
            resp.raise_for_status()
            
            # JSON feldolgozás
            data = resp.json()
            
            # Értékek kinyerése: ertek1, ertek2, ertek3
            if all(key in data for key in ["ertek1", "ertek2", "ertek3"]):
                new_values = [int(data["ertek1"]), int(data["ertek2"]), int(data["ertek3"])]
                
                # Nyers adatok tárolása
                RSSI_RAW = new_values.copy()
                
                # stabilitás kiszámítása
                stability = compute_stability_factor()
                RSSI_VALUES = smooth_values(RSSI_VALUES, new_values, stability)
                HISTORY.append(RSSI_VALUES.copy())
                if len(HISTORY) > HISTORY_LEN:
                    HISTORY.pop(0)
                
                # Nyomtatás terminálba
                print(f"[NYERS]  ertek1={RSSI_RAW[0]:3d}, ertek2={RSSI_RAW[1]:3d}, ertek3={RSSI_RAW[2]:3d}")
                print(f"[SZURT]  RSSI={RSSI_VALUES} | stabilitas={stability:.2f}")

                distances = [rssi_to_distance(v) for v in RSSI_VALUES]
                x, y = trilateration(ANCHORS[0], ANCHORS[1], ANCHORS[2], *distances)
                print(f"[POZICIO] x={x:.2f}, y={y:.2f}, tavolsagok={[round(d, 2) for d in distances]}")
                print("-" * 60)
                
                latest_position = {
                    "x": round(x, 2), 
                    "y": round(y, 2), 
                    "distances": distances, 
                    "rssi": RSSI_VALUES,
                    "rssi_raw": RSSI_RAW
                }
            else:
                print("[HIBA] Hianyzo mezok: ertek1, ertek2, ertek3")

        except json.JSONDecodeError as e:
            print(f"[HIBA] JSON feldolgozas: {e}")
        except Exception as e:
            print(f"[HIBA] Lekeresben: {e}")
        time.sleep(INTERVAL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI életcikluskezelés"""
    global STOP_FLAG
    STOP_FLAG = False
    thread = threading.Thread(target=fetch_rssi_loop, daemon=True)
    thread.start()
    print("[OK] Haatterfolyamat elindult...")
    try:
        yield
    finally:
        STOP_FLAG = True
        print("[STOP] Haatterfolyamat leallt.")


app = FastAPI(title="Dinamikus RSSI API", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("webpage2.html", "r", encoding="utf-8") as f:
        html = f.read()
    return HTMLResponse(content=html)

@app.get("/data")
async def get_data():
    """Aktuális pozíció, távolságok és RSSI értékek"""
    return JSONResponse(latest_position)

@app.get("/rssi")
def get_rssi():
    """Aktuális szűrt RSSI értékek"""
    return JSONResponse({"rssi": RSSI_VALUES})


@app.get("/status")
def get_status():
    """Stabilitási állapot és paraméterek"""
    stability = compute_stability_factor()
    return {
        "rssi": RSSI_VALUES,
        "stability": round(stability, 2),
        "history_len": len(HISTORY),
        "interval": INTERVAL
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port="5002")