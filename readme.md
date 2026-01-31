# Prospektmaschine Hypermärkte Scraper

Python 3 konzolový scraper, ktorý parsuje stránku  
https://www.prospektmaschine.de/hypermarkte/  
a sťahuje zoznam **aktuálne platných letákov** pre všetky reťazce v danej kategórii.

Výstupom je **JSON súbor** s normalizovanými dátami (dátumy, názvy, náhľady).

---

## ✨ Funkcionalita

- načíta kategóriu **Hypermärkte**
- identifikuje všetky relevantné obchody (≈ 40–50)
- pre každý obchod:
  - nájde odkazy na aktuálne letáky
  - otvorí detail letáku
  - vyparsuje:
    - názov obchodu
    - názov letáku
    - platnosť (valid_from / valid_to)
    - thumbnail prvej strany letáku
- výstup uloží do JSON súboru

---

## 📦 Výstupný formát (príklad)

```json
[
  {
    "title": "Prospekt",
    "thumbnail": "https://eu.leafletscdns.com/.../0.jpg",
    "shop_name": "HERKULES",
    "valid_from": "2026-02-02",
    "valid_to": "2026-02-07",
    "parsed_time": "2026-01-31 16:04:26"
  }
]
