import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "ideas.db")


def get_connection() -> sqlite3.Connection:  # konekcija baze i backend-a
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS korisnik (
    idkorisnika    INTEGER PRIMARY KEY AUTOINCREMENT,
    ime            TEXT NOT NULL,
    prezime        TEXT NOT NULL,
    mail           TEXT NOT NULL UNIQUE,
    korisnickoime  TEXT NOT NULL UNIQUE,
    lozinka        TEXT NOT NULL,              -- čuvaj HASH, nikad običan tekst!
    uloga          TEXT NOT NULL DEFAULT 'korisnik'
);

CREATE TABLE IF NOT EXISTS staniste (
    idstaniste        INTEGER PRIMARY KEY AUTOINCREMENT,
    naziv             TEXT NOT NULL UNIQUE,
    tipstanista       TEXT NOT NULL,
    opis              TEXT,
    geografskasirina  REAL NOT NULL,
    geografskaduzina  REAL NOT NULL,
    povrsina          REAL,
    created_at        TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dron (
    dronid         INTEGER PRIMARY KEY AUTOINCREMENT,
    model          TEXT NOT NULL UNIQUE,
    proizvodjac    TEXT NOT NULL,
    datumnabavke   TEXT,                       -- 'YYYY-MM-DD'
    status         INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS izvestaj (
    idizvestaj    INTEGER PRIMARY KEY AUTOINCREMENT,
    datumizrade   TEXT DEFAULT CURRENT_TIMESTAMP,
    naslov        TEXT NOT NULL,
    sadrzaj       TEXT NOT NULL,
    stanisteid    INTEGER NOT NULL REFERENCES staniste(idstaniste),
    korisnikid    INTEGER NOT NULL REFERENCES korisnik(idkorisnika)
);

CREATE TABLE IF NOT EXISTS prijava (
    idprijava         INTEGER PRIMARY KEY AUTOINCREMENT,
    naslov            TEXT NOT NULL,
    opis              TEXT NOT NULL,
    datumprijave      TEXT DEFAULT CURRENT_TIMESTAMP,
    geografskasirina  REAL NOT NULL,
    geografskaduzina  REAL NOT NULL,
    status            INTEGER NOT NULL DEFAULT 0,
    korisnikid        INTEGER NOT NULL REFERENCES korisnik(idkorisnika)
);

CREATE TABLE IF NOT EXISTS misija (
    idmisije         INTEGER PRIMARY KEY AUTOINCREMENT,
    naziv            TEXT NOT NULL,
    datum            TEXT NOT NULL,            -- 'YYYY-MM-DD'
    vremepocetka     TEXT NOT NULL,            -- 'HH:MM'
    vremezavrsetka   TEXT NOT NULL,
    visinaleta       REAL NOT NULL,
    status           INTEGER NOT NULL DEFAULT 0,
    stanisteid       INTEGER NOT NULL REFERENCES staniste(idstaniste),
    dronid           INTEGER NOT NULL REFERENCES dron(dronid),
    korisnikid       INTEGER NOT NULL REFERENCES korisnik(idkorisnika)
);

CREATE TABLE IF NOT EXISTS snimak (
    idsnimak          INTEGER PRIMARY KEY AUTOINCREMENT,
    nazivfajla        TEXT NOT NULL,
    putanjafajla      TEXT NOT NULL,
    datumsnimanja     TEXT NOT NULL,
    vremesnimanja     TEXT NOT NULL,
    geografskasirina  REAL NOT NULL,
    geografskaduzina  REAL NOT NULL,
    nadmorskavisina   REAL,
    misijaid          INTEGER NOT NULL REFERENCES misija(idmisije)
);

CREATE TABLE IF NOT EXISTS analiza (
    idanaliza        INTEGER PRIMARY KEY AUTOINCREMENT,
    datumanalize     TEXT DEFAULT CURRENT_TIMESTAMP,
    tippromene       TEXT NOT NULL,
    opisrezultata    TEXT NOT NULL,
    nivopouzdanosti  REAL,
    snimakid         INTEGER NOT NULL REFERENCES snimak(idsnimak),
    korisnikid       INTEGER NOT NULL REFERENCES korisnik(idkorisnika)
);

CREATE TABLE IF NOT EXISTS zadatak (
    idzadatak       INTEGER PRIMARY KEY AUTOINCREMENT,
    naziv           TEXT NOT NULL,
    opis            TEXT NOT NULL,
    prioritet       INTEGER NOT NULL DEFAULT 1,
    status          INTEGER NOT NULL DEFAULT 0,
    datumkreiranja  TEXT DEFAULT CURRENT_TIMESTAMP,
    rok             TEXT,
    analizaid       INTEGER REFERENCES analiza(idanaliza),
    korisnikid      INTEGER REFERENCES korisnik(idkorisnika)
);
"""


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()


# ---------- DRON ----------
def create_drone(model: str, proizvodjac: str, datumnabavke: str | None, status: int) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO dron (model, proizvodjac, datumnabavke, status) VALUES (?, ?, ?, ?)",
            (model, proizvodjac, datumnabavke, status),
        )
        new_id = cursor.lastrowid
    return get_drone(new_id)


def list_drones() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM dron ORDER BY dronid DESC").fetchall()
    return [dict(row) for row in rows]


def get_drone(dronid: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM dron WHERE dronid = ?", (dronid,)).fetchone()
    return dict(row) if row else None


def update_drone(dronid: int, model: str, proizvodjac: str, datumnabavke: str | None, status: int) -> dict | None:
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE dron SET model = ?, proizvodjac = ?, datumnabavke = ?, status = ? WHERE dronid = ?",
            (model, proizvodjac, datumnabavke, status, dronid),
        )
        if cursor.rowcount == 0:
            return None
    return get_drone(dronid)


def delete_drone(dronid: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM dron WHERE dronid = ?", (dronid,))
    return cursor.rowcount > 0



# ---------- KORISNIK ----------

def create_user(ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str, uloga: str) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO korisnik (ime, prezime, mail, korisnickoime, lozinka, uloga) VALUES (?, ?, ?, ?, ?, ?)",
            (ime, prezime, mail, korisnickoime, lozinka, uloga),
        )
        new_id = cursor.lastrowid
    return get_user(new_id)


def update_user(idkorisnika: int, ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str, uloga: str) -> dict | None:
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE korisnik SET ime = ?, prezime = ?, mail = ?, korisnickoime = ?, lozinka = ?, uloga = ? WHERE idkorisnika = ?",
            (ime, prezime, mail, korisnickoime, lozinka, uloga, idkorisnika),
        )
        if cursor.rowcount == 0:
            return None
    return get_user(idkorisnika)



def list_users() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM korisnik ORDER BY idkorisnika DESC").fetchall()
    return [dict(row) for row in rows]


def get_user(idkorisnika: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM korisnik WHERE idkorisnika = ?", (idkorisnika,)).fetchone()
    return dict(row) if row else None





def delete_user(idkorisnika: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM korisnik WHERE idkorisnika = ?", (idkorisnika,))
    return cursor.rowcount > 0