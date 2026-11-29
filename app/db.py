import os
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("Nije postavljen DATABASE_URL u .env fajlu.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db() -> None:
    # Tabela već postoji u Supabase-u — samo proveravamo konekciju
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")


# ---------- DRON ----------
def create_drone(model: str, proizvodjac: str, datumnabavke: str | None, status: int) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                INSERT INTO dron (model, proizvodjac, datumnabavke, status)
                VALUES (%s, %s, %s, %s)
                RETURNING *
                """,
                (model, proizvodjac, datumnabavke, status),
            ).fetchone()
        conn.commit()
    return row


def list_drones() -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            rows = cur.execute("SELECT * FROM dron ORDER BY dronid DESC").fetchall()
    return list(rows)


def get_drone(dronid: int) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute("SELECT * FROM dron WHERE dronid = %s", (dronid,)).fetchone()
    return row


def update_drone(dronid: int, model: str, proizvodjac: str, datumnabavke: str | None, status: int) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                UPDATE dron
                SET model = %s, proizvodjac = %s, datumnabavke = %s, status = %s
                WHERE dronid = %s
                RETURNING *
                """,
                (model, proizvodjac, datumnabavke, status, dronid),
            ).fetchone()
        conn.commit()
    return row


def delete_drone(dronid: int) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM dron WHERE dronid = %s", (dronid,))
            deleted = cur.rowcount > 0
        conn.commit()
    return deleted


# ---------- KORISNIK ----------
def create_user(ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str, uloga: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                INSERT INTO korisnik (ime, prezime, mail, korisnickoime, lozinka, uloga)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (ime, prezime, mail, korisnickoime, lozinka, uloga),
            ).fetchone()
        conn.commit()
    return row


def update_user(idkorisnika: int, ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str, uloga: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                UPDATE korisnik
                SET ime = %s, prezime = %s, mail = %s, korisnickoime = %s, lozinka = %s, uloga = %s
                WHERE idkorisnika = %s
                RETURNING *
                """,
                (ime, prezime, mail, korisnickoime, lozinka, uloga, idkorisnika),
            ).fetchone()
        conn.commit()
    return row


def list_users() -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            rows = cur.execute("SELECT * FROM korisnik ORDER BY idkorisnika DESC").fetchall()
    return list(rows)


def get_user(idkorisnika: int) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute("SELECT * FROM korisnik WHERE idkorisnika = %s", (idkorisnika,)).fetchone()
    return row


def delete_user(idkorisnika: int) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM korisnik WHERE idkorisnika = %s", (idkorisnika,))
            deleted = cur.rowcount > 0
        conn.commit()
    return deleted


def authenticate_user(korisnickoime: str, lozinka: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                SELECT idkorisnika, ime, prezime, mail, korisnickoime, uloga
                FROM korisnik
                WHERE korisnickoime = %s AND lozinka = %s
                """,
                (korisnickoime, lozinka),
            ).fetchone()
    return row
