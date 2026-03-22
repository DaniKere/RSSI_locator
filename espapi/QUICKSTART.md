# 🚀 Gyors Indítási Útmutató

## 1️⃣ Előfeltételek

```bash
pip install fastapi uvicorn requests numpy
```

## 2️⃣ Szerver indítása

```bash
python main.py
```

Várt kimenet:
```
INFO:     Uvicorn running on http://127.0.0.1:5001
✅ Háttérfolyamat elindult...
```

## 3️⃣ Felhasználói felület megnyitása

Nyisson meg a böngészőt és menjen ide:
```
http://localhost:5001
```

## 4️⃣ Alapvető beállítás (5 perc)

### A. Beacon pozíciók beállítása
A térkép bal felső sarkában:
- **B1:** X=50, Y=50 (bal felül)
- **B2:** X=350, Y=50 (jobb felül)
- **B3:** X=200, Y=350 (alul középen)

Majd kattintson: **🔄 Frissítés**

### B. RSSI kalibrálás
1. Mérje meg az **RSSI értéket pontosan 1 méter távolságban**
2. Írja be ezt az értéket a **TxPower** csúszkába
3. Állítsa az **n faktort** a terület alapján:
   - Nyílt tér: **2.0**
   - Átlagos belső: **2.5**
   - Sok akadály: **3.0+**

### C. Valós idejű pozíciókövetés
1. Kattintson: **▶️ Pozíciókövetés indítása**
2. Sétáljon körbe az épületben
3. Figyelje meg, ahogy a piros marker követi a mozgást

## 5️⃣ Hibaelhárítás

### "Hálózati hiba" üzenet
- Ellenőrizze, hogy a szerver fut-e
- Nyomja meg az F12 billentyűt a konzolhoz, és nézzen meg hibaüzeneteket

### A pozíció nem mozdul
- Az RSSI értékek valóban változnak-e? (bal oldali status panel)
- Van-e 3 beacon az adatforrásban? (`http://192.168.43.50/disp`)

### Nagyon ingadozó pozíció
- Növelje a "Szűrés erőssége" csúszkát (0.5 \~ 0.8)

---

## 📋 Fájlok az Ön munkakönyvtárában

- **main.py** - FastAPI szerver (háttér)
- **webpage2.html** - Webes felhasználói felület
- **test_system.py** - A rendszer tesztje
- **README.md** - Teljes dokumentáció
- **QUICKSTART.md** - Ez a fájl

---

## 🎯 Tipikus munkafolyamat

```
1. szerver indítása
                ↓
2. böngészőben megnyitás (localhost:5001)
                ↓
3. Beacon pozíciók beállítása
                ↓
4. RSSI kalibrálása (TxPower, n faktor)
                ↓
5. "Pozíciókövetés indítása" gomb
                ↓
6. Mozogjon, és figyelje meg a pozíciót
```

---

## 💡 Tipp az első futtatáshoz

Ha tesztelni szeretne az `http://192.168.43.50/disp` nélkül, szimmulálja az adatot:

```python
# main.py 82-84. sor módosítása:
# Helyett a fetch_rssi_loop() függvényt használó kódot,
# tesztelni lehet állandó RSSI értékekkel:

RSSI_VALUES = [-65, -70, -75]  # Szimulált értékek
```

---

**Sok sikert a helymeghatározáshoz! 📍**
