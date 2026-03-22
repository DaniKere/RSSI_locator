# file: rssi_api_dynamic.py
import asyncio
import numpy as np

from fastapi.responses import JSONResponse, HTMLResponse
from contextlib import asynccontextmanager
import requests, threading, time, re, statistics

# --- Globális változók ---
RSSI_VALUES = [999, 999, 999]
ANCHORS = [(0, 0), (3, 0), (2.5, 3)]
#latest_position = {"x": 0, "y": 0, "distances": [], "rssi": []}
HISTORY = []           # az utolsó mérések listája (pl. 20 elem)
STOP_FLAG = False

# --- Paraméterek ---
URL = "http://192.168.43.30/data"
INTERVAL = 2           # másodpercenkénti frissítés
HISTORY_LEN = 5      # hány értéket tartson meg a stabilitás méréséhez
MIN_VALID = -120
MAX_VALID = -2

def rssi_to_distance(rssi, A=-40, n=10):
    return 10 ** ((A - rssi) / (10 * n))

def trilateration(p1, p2, p3, r1, r2, r3):
    A = 2 * (p2[0] - p1[0])
    B = 2 * (p2[1] - p1[1])
    C = r1**2 - r2**2 - p1[0]**2 + p2[0]**2 - p1[1]**2 + p2[1]**2
    D = 2 * (p3[0] - p2[0])
    E = 2 * (p3[1] - p2[1])
    F = r2**2 - r3**2 - p2[0]**2 + p3[0]**2 - p2[1]**2 + p3[1]**2
    x = (C * E - F * B) / (E * A - B * D)
    y = (C * D - A * F) / (B * D - A * E)
   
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
    global RSSI_VALUES, STOP_FLAG, HISTORY

    while not STOP_FLAG:
        try:
            resp = requests.get(URL, timeout=5)
            resp.raise_for_status()
            text = resp.text.strip()
            numbers = re.findall(r"-?\d+", text)
            if len(numbers) >= 3:
                new_values = [int(n) for n in numbers[:3]]
                # stabilitás kiszámítása
                stability = compute_stability_factor()
                RSSI_VALUES = new_values #smooth_values(RSSI_VALUES, new_values, stability)
                HISTORY.append(RSSI_VALUES.copy())
                if len(HISTORY) > HISTORY_LEN:
                    HISTORY.pop(0)
                print(f"RSSI: {RSSI_VALUES} | stabilitás: {stability:.2f}")

            distances = [rssi_to_distance(v) for v in RSSI_VALUES]
            x, y = trilateration(ANCHORS[0], ANCHORS[1], ANCHORS[2], *distances)
            print (f" Koordinatak:{x,y}")
            global latest_position 
            latest_position = {"x": round(x,2), "y": round(y,2), "distances": distances, "rssi": RSSI_VALUES}

        except Exception as e:
            print("⚠️ Hiba a lekérésben:", e)
        time.sleep(INTERVAL)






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
    fetch_rssi_loop()
    
    