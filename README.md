# 🚁 Inovativni projekat — monitoring staništa dronovima

Bekend za praćenje staništa pomoću dronova: evidencija dronova, misija, snimaka i analiza.

Pravimo pravi bekend koji:

- čuva podatke u **bazi podataka** (SQLite) — **CRUD**: Create, Read, Update, Delete
- ima povezane tabele (strani ključevi): korisnik, stanište, dron, misija, snimak, analiza, zadatak, prijava, izveštaj
- može da se testira kroz pregledač (Swagger UI)

---

## 🗺️ Šta je gotovo, a šta tek dolazi

| Resurs | Status |
|---|---|
| Dron (`/dronovi`) | ✅ CRUD |
| Stanište | 🔜 |
| Korisnik (+ login) (`/korisnici`) | ✅ CRUD |
| Misija | 🔜 |
| Snimak | 🔜 |
| Analiza | 🔜 |
| Zadatak | 🔜 |
| Prijava | 🔜 |
| Izveštaj | 🔜 |

Sve tabele se prave automatski pri prvom pokretanju servera (`init_db()` u `app/db.py`).

---

## 🛠️ Šta ti treba

- **Python 3.11 ili noviji** → https://www.python.org/downloads/
  - **Windows:** pri instalaciji OBAVEZNO štikliraj „Add Python to PATH"! Ako `python --version` otvori Microsoft Store, instaliraj sa python.org (ne iz Store-a), pa zatvori i ponovo otvori terminal.
- **Git** → https://git-scm.com/downloads
- Uređivač koda: **VS Code** (preporuka)

Proveri da li je sve tu (u terminalu):

```bash
python --version     # macOS/Linux: možda python3 --version
git --version
```

---

## 🚀 Pokretanje (korak po korak)

### 1. Kloniraj projekat

```bash
git clone https://github.com/camparevic22/Inovation.git
cd Aplikacija
```

### 2. Napravi virtuelno okruženje (venv)

„Kutija" u koju instaliramo biblioteke samo za ovaj projekat.

| Sistem | Komanda za pravljenje | Komanda za aktiviranje |
|---|---|---|
| Windows (PowerShell) | `python -m venv .venv` | `.venv\Scripts\Activate.ps1` |
| Windows (cmd) | `python -m venv .venv` | `.venv\Scripts\activate.bat` |
| macOS / Linux | `python3 -m venv .venv` | `source .venv/bin/activate` |

Kad je aktivno, videćeš `(.venv)` na početku reda u terminalu. ✅

> Windows greška „running scripts is disabled"? Pokreni jednom: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` pa probaj ponovo.

U VS Code-u izaberi ovaj interpreter: `Ctrl+Shift+P` → **Python: Select Interpreter** → onaj sa `.venv`.

### 3. Instaliraj biblioteke

```bash
pip install -r requirements.txt
```

### 4. Pokreni server

```bash
uvicorn app.main:app --reload
```

Otvori u pregledaču:

- http://127.0.0.1:8000/docs → **Swagger UI** — tu klikćeš i testiraš sve 🎮

`--reload` znači: kad sačuvaš fajl, server se sam restartuje. Zaustavljanje: `Ctrl + C`.

---

## 📁 Struktura projekta

```
app/
  __init__.py
  db.py         # konekcija, SCHEMA (sve tabele), SQL funkcije
  schemas.py    # Pydantic modeli (šta ulazi i izlazi iz API-ja)
  main.py       # FastAPI endpointi
requirements.txt
```

---

## 🗄️ Gde je baza?

Kad prvi put pokreneš server, pojavi se fajl `ideas.db` — to je cela baza! Možeš da je otvoriš programom **DB Browser for SQLite** (https://sqlitebrowser.org) i gledaš kako se redovi pojavljuju dok šalješ zahteve.

Hoćeš od nule? Ugasi server i obriši `ideas.db`. Napraviće se ponovo.

Putanju do baze možeš da promeniš promenljivom okruženja `DB_PATH`.

> ⚠️ Ako menjaš `SCHEMA` u `db.py`, obriši staru bazu — `CREATE TABLE IF NOT EXISTS` ne menja tabele koje već postoje.

---

## 🧪 Brzi test (dron)

U Swagger UI-ju (`/docs`) probaj:

1. `POST /dronovi` sa telom:
   ```json
   {
     "model": "Mavic 3",
     "proizvodjac": "DJI",
     "datumnabavke": "2026-03-15",
     "status": 0
   }
   ```
2. `GET /dronovi` → vidiš novog drona
3. `PUT /dronovi/1` → izmeni ga
4. `DELETE /dronovi/1` → obriši ga

Greške koje treba da vidiš: **409** za dron sa istim modelom ili za brisanje drona koji se koristi u misiji, **404** za nepostojeći ID.

---

## 🔐 Šta NE ide na GitHub

`.venv/`, `__pycache__/`, `*.db` i `.env` su u `.gitignore`.
