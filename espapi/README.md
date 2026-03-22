# Helymeghatározó Rendszer - RSSI Trilateration UI

## 📍 Rendszer leírása

Ez egy valós idejű helymeghatározó rendszer, amely RSSI (Received Signal Strength Indicator) értékek alapján trilateration algoritmussal számítja ki a felhasználó pozícióját három beacon (rádióadó) segítségével.

### Komponensek:
1. **Backend (`main.py`)** - FastAPI szerver
   - Folyamatos RSSI adatgyűjtés: `http://192.168.43.50/disp`
   - Dinamikus szűrés és stabilizáció
   - Trilateration kalkuláció
   
2. **Frontend (`webpage2.html`)** - Interaktív web UI
   - Valós idejű pozíció megjelenítés
   - Beacon pozíciók konfigurálása
   - RSSI kalibrációs paraméterek beállítása

---

## 🚀 Indítás

### Követelmények
```bash
pip install fastapi uvicorn requests numpy
```

### Szerver indítása
```bash
python main.py
```
A szerver a http://localhost:5001 címen fut.

---

## ⚙️ Kalibráció és Konfiguráció

### 1. **Beacon Pozíciók beállítása**
   - Navigate to: **"Beacon koordináták (képpont)"** panel
   - Adjuk meg a 3 beacon (B1, B2, B3) **fizikai pozícióját az épületben** képpontban
   - Ezek az alappontok, ahonnan az RSSI értékeket kapjuk
   - **Tipp:** Egy 400x400 pixel-es térképhez a sarokpontok jók lehetnek
     - B1: (50, 50) - bal felső
     - B2: (350, 50) - jobb felső
     - B3: (200, 350) - alul középen

### 2. **RSSI Kalibrálása (KRITIKUS!)**
   
   Az alábbi paraméterek befolyásolják az RSSI → távolság konverziót:
   
   **TxPower (-59 dBm alapértelmezés)**
   - Ez az RSSI érték 1 méter távolságban
   - **Kalibrálás:** Mérjen RSSI-t pontosan 1 méter távolságban, majd állítsa erre az értékre
   - Típikus értékek: -50 ~ -70 dBm (az eszköz teljesítménytől függ)
   
   **n faktor (2.0 alapértelmezés)**
   - Az útcsillapítás mértéke (path loss exponent)
   - Szabadtérben: n = 2
   - Beltérben faladakkal: n = 2.5 ~ 3.5
   - Sok akadályban: n = 3 ~ 4
   - **Kalibrálás:** Mérje meg a tényleges távolságokat több pontban, majd finomhangolja az n értéket
   
   **Szűrés erőssége (0.3 alapértelmezés)**
   - 0 = nincs szűrés (zajosabb, de gyorsabban követi a mozgást)
   - 1 = teljes szűrés (sima, de lassúbb követés)
   - Ajánlott: 0.2 ~ 0.5

### 3. **Trilateration alapján működés**

Képlet:
```
távolság = 10^((TxPower - RSSI) / (10 * n))
```

Például TxPower=-59, n=2:
- RSSI=-59 dBm → 1 méter
- RSSI=-69 dBm → ~10 méter
- RSSI=-79 dBm → ~100 méter

---

## 🎮 Kezelőfelület használata

### Főképernyő (jobb oldal)
- **Térkép:** A beaconok (kék pontok) és a számított pozíció (piros marker) megjelenítése
- **Szürke körök:** Az RSSI alapján számított távolságok (vizualizáció)
- **Status panel:** Aktuális pozíció, RSSI értékek, utolsó frissítés időpontja

### Vezérlés
1. **Frissítés gomb** - Alkalmazzon új beacon pozíciókat
2. **Pozíciókövetés indítása** - Elindítja az adatgyűjtést és -megjelenítést
3. **Leállítás** - Megállítja a valós idejű frissítést

---

## 📊 API Végpontok

### `GET /`
Betölti a HTML felületet.

### `GET /data`
```json
{
  "x": 123.45,
  "y": 234.56,
  "distances": [1.23, 2.34, 3.45],
  "rssi": [-65, -70, -75]
}
```

### `GET /rssi`
```json
{
  "rssi": [-65, -70, -75]
}
```

### `GET /status`
```json
{
  "rssi": [-65, -70, -75],
  "stability": 0.45,
  "history_len": 5,
  "interval": 2
}
```

---

## 🔧 Hibaelhárítás

### Probléma: "Hiba!" jelenik meg a Status panelen
- Ellenőrizze, hogy a szerver fut-e (`localhost:5001`)
- Console-ban (F12) nézze meg a hibákat

### Probléma: A pozíció nagyon ingadozik
- Növelje a **"Szűrés erőssége"** értéket (nagyobb smoothing)
- Ellenőrizze az RSSI minőségét az épület felépítménye miatt

### Probléma: A pozíció nem mozdul
- Ellenőrizze, hogy az RSSI értékek változnak-e
- A beacon pozíciókat helyesen adta-e meg literálban

### Probléma: A trilateration "Szinguláris mátrix" error
- A három beacon nem lehet egy vonalban
- Helyezze a beaconokat egy háromszög alakban

---

## 📈 Tipp a Pontossághoz

1. **Kalibráljon otthon**
   - Mérjen RSSI értékeket ismert távolságoknál
   - Kalibrálja a TxPower-t és n faktort
   - Írja fel az eredményeket

2. **Teszteljen gyakorisággal**
   - Indítson pozíciókövetést
   - Sétáljon körbe az épületben
   - Ellenőrizze, hogy a pozíció valóban követi-e a mozgást

3. **Szűréshez**
   - Nem stabil jelhez: nagyobb smoothing (0.5+)
   - Gyors mozgáshoz: kisebb smoothing (0.2 alatt)

---

## 📝 Konfigurációs Paraméterek (main.py)

```python
URL = "http://192.168.43.50/disp"  # Bevitel adatforrás
INTERVAL = 2                        # Frissítési intervallum másodpercben
HISTORY_LEN = 5                     # Stabilitásszámítás memória
MIN_VALID = -120                    # Minimális RSSI
MAX_VALID = -2                      # Maximális RSSI
```

---

## 🎯 Jó Gyakorlatok

- **Stabilitás:** Használjon erősebb szűrést instabil jelek esetén
- **Pontosság:** Szanáljon az RSSI kalibrációhoz
- **Geometria:** A beaconok egy megfelelő háromszöget alkossanak
- **Akadályok:** Minimalizálja a fém és víz közötti helyzeteket

---

Szerző: RSSI Trilateration System  
Dátum: 2026-03-21  
Verzió: 1.0
