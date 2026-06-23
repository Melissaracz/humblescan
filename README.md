# 🌿 Humble Scan

> Eerlijk voor jouw kleintje — Baby & kinder snacks analyser

## Installatie in PyCharm

### 1. Maak een virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 2. Installeer dependencies
```bash
pip install -r requirements.txt
```

### 3. Start de app
```bash
streamlit run app.py
```

De database (`snacks.db`) wordt automatisch aangemaakt bij het eerste opstarten.

---

## Projectstructuur

```
humble_scan/
├── app.py           # Hoofd Streamlit app (alle sessies)
├── database.py      # SQLite setup + demo data (Sessie 1)
├── logic.py         # Auth + AI analyse (Sessies 3 & 4)
├── branding.py      # Logo generator + naam check (Sessie 5)
├── requirements.txt
└── snacks.db        # Automatisch aangemaakt
```

## Sessie-overzicht

| Sessie | Bestand | Inhoud |
|--------|---------|--------|
| 1 | `database.py` | SQLite database setup, tabellen, demo data |
| 2 | `app.py` | Streamlit UI, snacks overzicht, detailpagina, health bar |
| 3 | `logic.py` | Login, registratie, hashed passwords, sessies |
| 4 | `logic.py` | Rule-based AI analyse, gezondheidsscore |
| 5 | `branding.py` | Logo generator, kleurenpalet, naam check |
| 6 | `app.py` | Scanner tab (upload + naam matching) |
| 7 | `app.py` | Social feed, posts, likes, comments |
| 8 | `app.py` | Prijsvergelijking, winkels, suggesties |

## Demo login
- **Gebruiker:** `admin`
- **Wachtwoord:** `admin123`

## Logo genereren (Sessie 5)
```bash
python branding.py
```
Genereert `humble_scan_logo.png` in de projectmap.

---

*Python 3 · Streamlit · SQLite · Geen externe API's*
