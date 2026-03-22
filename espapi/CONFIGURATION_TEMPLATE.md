# Konfigurációs Template - RSSI Trilateration

## 📊 A Te Helymeghatározó Rendszered Konfigurációja

Az alábbi értékeket mérve kalibráld be az alkalmazást:

### 1. Beacon Pozíciók (képppen koordináták)
```
Épület dimensions: ____W x ____H

B1 pozíció: ( ____ , ____ )  [bal felül]
B2 pozíció: ( ____ , ____ )  [jobb felül]
B3 pozíció: ( ____ , ____ )  [alul középen]

Beacon-Beacon távolságok (valódi méter):
  B1-B2: ____ m
  B2-B3: ____ m
  B1-B3: ____ m
```

### 2. RSSI Kalibrálás

#### TxPower mérése (1 méter távolság)
```
Mérési pont: 1 méter távolság az eszköztől
Mért RSSI: ____ dBm  ← Ez a TxPower érték
Mérések (ismétlés): _____ , _____ , _____
Átlag: ____ dBm

TxPower végső érték: ____ dBm
```

#### Path Loss Exponent (n faktor)
```
Mérési pontok és valódi távolságok:

Pont 1: Távolság = ____ m | Mért RSSI = ____ dBm
Pont 2: Távolság = ____ m | Mért RSSI = ____ dBm
Pont 3: Távolság = ____ m | Mért RSSI = ____ dBm
Pont 4: Távolság = ____ m | Mért RSSI = ____ dBm

Ajánlott n szám a környezethez:
  ☐ Nyílt tér (kevés akadály)         → n = 2.0 ~ 2.2
  ☐ Normál belső (néhány fal)         → n = 2.5 ~ 2.8
  ☐ Ma akadályok (sok fal, fém)       → n = 3.0 ~ 3.5
  ☐ Nagyon akadályok (sokat végig)    → n = 3.5 ~ 4.0

Kiválasztott n érték: ____
```

#### Szűrés erősség (smoothing)
```
Jel stabilitása:
  ☐ Nagyon stabil (ritkán ingadozik)       → smoothing = 0.1 ~ 0.3
  ☐ Normál stabil (néha ingadozik)         → smoothing = 0.3 ~ 0.5
  ☐ Ingadozó (gyakran változik)            → smoothing = 0.5 ~ 0.7
  ☐ Nagyon ingadozó (kaotikus)             → smoothing = 0.7 ~ 1.0

Kiválasztott érték: ____
```

### 3. Végső Konfigurációs Paraméterek

```
┌─────────────────────────────┐
│ ALKALMAZ A WEBFELÜLETEN     │
├─────────────────────────────┤
│ TxPower:  ____ dBm          │
│ n faktor: ____ (0 tizedesjegy)  │
│ Smoothing: ____ (0.0 ~ 1.0)  │
│ B1: (____, ____)            │
│ B2: (____, ____)            │
│ B3: (____, ____)            │
└─────────────────────────────┘
```

### 4. Pontosság Tesztelése

```
Teszt pont 1:
  Valódi pozíció: ( ____ , ____ )
  Mért pozíció:    ( ____ , ____ )
  Hiba: ____ cm

Teszt pont 2:
  Valódi pozíció: ( ____ , ____ )
  Mért pozíció:    ( ____ , ____ )
  Hiba: ____ cm

Teszt pont 3:
  Valódi pozíció: ( ____ , ____ )
  Mért pozíció:    ( ____ , ____ )
  Hiba: ____ cm

Átlagos hiba: ____ cm
Pontosság: ☐ Jó (< 1m)  ☐ Elfogadható (1-5m)  ☐ Szükséges javítás (> 5m)
```

### 5. Adatforrás Konfigurációja

```
Endpoint URL: http://192.168.43.50/disp

RSSI érték formátum a válaszban:
  [szöveg] -65 -70 -75 [szöveg]
  
  Elvárt RSSI értékek száma: 3 (B1, B2, B3)
  Atual tartomány: [ -120 , -2 ] dBm
```

### 6. Közlekedési Frekvencia Beállítás

```
main.py:20. sor:
  INTERVAL = 2    # Másodpercenkénti frissítés

Ajánlott értékek:
  ☐ Gyors követés (mozgó tárgy):     INTERVAL = 1
  ☐ Normál követés (járkáló):        INTERVAL = 2
  ☐ Lassú követés (stabil):          INTERVAL = 5
  
Kiválasztott: INTERVAL = ____ másodperc
```

---

## 🧪 Mérési Log

```
Dátum: ____________
Helyszín: ___________________________
Felhasználó: _________________________

Nap: Hét pont:
├─ 1. pont: ( ____ , ____ ) ± ____ cm
├─ 2. pont: ( ____ , ____ ) ± ____ cm
├─ 3. pont: ( ____ , ____ ) ± ____ cm
└─ 4. pont: ( ____ , ____ ) ± ____ cm

Megjegyzések:
_________________________________
_________________________________
```

---

**Teljesítési dátum:** ___________
**Kalibráció által:** ___________
