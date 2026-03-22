#!/usr/bin/env python3
"""
Teszt script - RSSI Trilateration Rendszer ellenőrzése
"""

import requests
import time
import json

BASE_URL = "http://localhost:5001"

def test_connection():
    """Szerver kapcsolat tesztje"""
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=3)
        print("✅ Szerver kapcsolat: OK")
        return True
    except Exception as e:
        print(f"❌ Szerver kapcsolat: HIBA - {e}")
        return False

def test_data_endpoint():
    """Adatgyűjtés tesztje"""
    try:
        resp = requests.get(f"{BASE_URL}/data", timeout=3)
        resp.raise_for_status()
        data = resp.json()
        print(f"✅ /data végpont: OK")
        print(f"   Pozíció: ({data.get('x')}, {data.get('y')})")
        print(f"   RSSI: {data.get('rssi')}")
        print(f"   Távolságok: {[round(d, 2) for d in data.get('distances', [])]}")
        return True
    except Exception as e:
        print(f"❌ /data végpont: HIBA - {e}")
        return False

def test_rssi_endpoint():
    """RSSI végpont tesztje"""
    try:
        resp = requests.get(f"{BASE_URL}/rssi", timeout=3)
        resp.raise_for_status()
        data = resp.json()
        print(f"✅ /rssi végpont: OK")
        print(f"   RSSI értékek: {data.get('rssi')}")
        return True
    except Exception as e:
        print(f"❌ /rssi végpont: HIBA - {e}")
        return False

def test_status_endpoint():
    """Status végpont tesztje"""
    try:
        resp = requests.get(f"{BASE_URL}/status", timeout=3)
        resp.raise_for_status()
        data = resp.json()
        print(f"✅ /status végpont: OK")
        print(f"   Stabilitás: {data.get('stability')}")
        print(f"   Elmélet hossz: {data.get('history_len')}")
        return True
    except Exception as e:
        print(f"❌ /status végpont: HIBA - {e}")
        return False

def main():
    print("=" * 60)
    print("🧪 RSSI Trilateration Rendszer - Teszt")
    print("=" * 60)
    
    if not test_connection():
        print("\n⚠️  A szerver nem elérhető!")
        print("   Indítsa el: python main.py")
        return
    
    print("\nVégpontok tesztelése...\n")
    
    test_data_endpoint()
    print()
    test_rssi_endpoint()
    print()
    test_status_endpoint()
    
    print("\n" + "=" * 60)
    print("✅ Összes teszt befejezve!")
    print("\nAz alkalmazás indítható a böngészőben:")
    print(f"   {BASE_URL}")
    print("=" * 60)

if __name__ == "__main__":
    main()
