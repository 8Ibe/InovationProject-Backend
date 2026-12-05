import os
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row
import hashlib, hmac
from datetime import date

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("Nije postavljen DATABASE_URL u .env fajlu.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")


def _scrypt(lozinka: str, salt: bytes) -> bytes:
    return hashlib.scrypt(lozinka.encode(), salt=salt, n=2**14, r=8, p=5)


def hash_password(lozinka: str) -> str:
    salt = os.urandom(16)
    return f"{salt.hex()}:{_scrypt(lozinka, salt).hex()}"


def verify_password(lozinka: str, sacuvano: str) -> bool:
    try:
        salt, hes = sacuvano.split(":")
        return hmac.compare_digest(_scrypt(lozinka, bytes.fromhex(salt)), bytes.fromhex(hes))
    except (ValueError, AttributeError):
        return False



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
                (ime, prezime, mail, korisnickoime, hash_password(lozinka), uloga),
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
                (ime, prezime, mail, korisnickoime, hash_password(lozinka), uloga, idkorisnika),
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
                SELECT idkorisnika, ime, prezime, mail, korisnickoime, uloga, lozinka
                FROM korisnik
                WHERE korisnickoime = %s
                """,
                (korisnickoime,),
            ).fetchone()
    if row is None or not verify_password(lozinka, row.pop("lozinka")):
        return None
    return row



# ---------- POSTS ----------

def create_post(idkorisnika: int, naziv: str, opis: str, slika: str | None = None) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            row = cur.execute(
                """
                INSERT INTO objava (idkorisnika, naziv, opis, slika)
                VALUES (%s, %s, %s, %s)
                RETURNING *
                """,
                (idkorisnika, naziv, opis, slika),
            ).fetchone()
        conn.commit()
    return row


def list_feed(limit: int = 20, offset: int = 0) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            rows = cur.execute(
                """
                SELECT o.idobjave, o.idkorisnika, k.korisnickoime,
                       o.naziv, o.opis, o.slika, o.datum
                FROM objava o
                JOIN korisnik k ON k.idkorisnika = o.idkorisnika
                ORDER BY o.datum DESC, o.idobjave DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            ).fetchall()
    return list(rows)