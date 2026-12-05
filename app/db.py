import hashlib
import hmac
import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
KOLONE = "idkorisnika, ime, prezime, mail, korisnickoime, uloga, avatar"


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("Nije postavljen DATABASE_URL u .env fajlu.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def _one(sql: str, params: tuple = ()) -> dict | None:
    with get_connection() as conn:
        return conn.execute(sql, params).fetchone()


def _all(sql: str, params=()) -> list[dict]:
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def init_db() -> None:
    _one("SELECT 1")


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
def create_user(ime, prezime, mail, korisnickoime, lozinka, uloga) -> dict | None:
    return _one(
        f"""INSERT INTO korisnik (ime, prezime, mail, korisnickoime, lozinka, uloga)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING {KOLONE}""",
        (ime, prezime, mail, korisnickoime, hash_password(lozinka), uloga),
    )


def update_user(idkorisnika, ime, prezime, mail, korisnickoime, lozinka, uloga) -> dict | None:
    # lozinka=None znaci: ostaje stara (stari hes se NE hesira ponovo)
    hes = hash_password(lozinka) if lozinka else None
    return _one(
        f"""UPDATE korisnik
            SET ime = %s, prezime = %s, mail = %s, korisnickoime = %s,
                lozinka = COALESCE(%s, lozinka), uloga = %s
            WHERE idkorisnika = %s RETURNING {KOLONE}""",
        (ime, prezime, mail, korisnickoime, hes, uloga, idkorisnika),
    )


def list_users() -> list[dict]:
    return _all(f"SELECT {KOLONE} FROM korisnik ORDER BY idkorisnika DESC")


def get_user(idkorisnika: int) -> dict | None:
    return _one(f"SELECT {KOLONE} FROM korisnik WHERE idkorisnika = %s", (idkorisnika,))


def set_avatar(idkorisnika: int, avatar: str | None) -> dict | None:
    return _one(
        f"UPDATE korisnik SET avatar = %s WHERE idkorisnika = %s RETURNING {KOLONE}",
        (avatar, idkorisnika),
    )


def delete_user(idkorisnika: int) -> bool:
    return _one("DELETE FROM korisnik WHERE idkorisnika = %s RETURNING idkorisnika", (idkorisnika,)) is not None


def authenticate_user(korisnickoime: str, lozinka: str) -> dict | None:
    row = _one(f"SELECT {KOLONE}, lozinka FROM korisnik WHERE korisnickoime = %s", (korisnickoime,))
    if row is None or not verify_password(lozinka, row.pop("lozinka")):
        return None
    return row


# ---------- OBJAVE ----------
def create_post(idkorisnika, naziv, opis, slika=None, trka=None) -> dict | None:
    return _one(
        """INSERT INTO objava (idkorisnika, naziv, opis, slika, trka)
           VALUES (%s, %s, %s, %s, %s) RETURNING *""",
        (idkorisnika, naziv, opis, slika, trka),
    )


def list_feed(limit=20, offset=0, korisnik=0, autor=None) -> list[dict]:
    return _all(
        """SELECT o.idobjave, o.idkorisnika, k.korisnickoime, k.ime, k.prezime, k.avatar,
                  o.naziv, o.opis, o.slika, o.trka, o.datum,
                  (SELECT count(*) FROM lajk l WHERE l.idobjave = o.idobjave) AS broj_lajkova,
                  (SELECT count(*) FROM komentar c WHERE c.idobjave = o.idobjave) AS broj_komentara,
                  EXISTS (SELECT 1 FROM lajk l WHERE l.idobjave = o.idobjave
                          AND l.idkorisnika = %(korisnik)s) AS lajkovano
           FROM objava o
           JOIN korisnik k ON k.idkorisnika = o.idkorisnika
           WHERE (%(autor)s::bigint IS NULL OR o.idkorisnika = %(autor)s::bigint)
           ORDER BY o.datum DESC, o.idobjave DESC
           LIMIT %(limit)s OFFSET %(offset)s""",
        {"limit": limit, "offset": offset, "korisnik": korisnik, "autor": autor},
    )


def delete_post(idobjave: int, idkorisnika: int) -> bool:
    return _one(
        "DELETE FROM objava WHERE idobjave = %s AND idkorisnika = %s RETURNING idobjave",
        (idobjave, idkorisnika),
    ) is not None


def toggle_like(idobjave: int, idkorisnika: int) -> dict:
    with get_connection() as conn:
        obrisano = conn.execute(
            "DELETE FROM lajk WHERE idobjave = %s AND idkorisnika = %s", (idobjave, idkorisnika)
        ).rowcount
        if not obrisano:
            conn.execute(
                "INSERT INTO lajk (idobjave, idkorisnika) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (idobjave, idkorisnika),
            )
        broj = conn.execute("SELECT count(*) AS n FROM lajk WHERE idobjave = %s", (idobjave,)).fetchone()["n"]
    return {"lajkovano": not obrisano, "broj_lajkova": broj}


# ---------- NOTIFIKACIJE ----------
def list_notifications(idkorisnika: int) -> list[dict]:
    return _all(
        """SELECT n.tip, k.korisnickoime, o.naziv, n.datum
           FROM (SELECT 'lajk' AS tip, idobjave, idkorisnika, datum FROM lajk
                 UNION ALL
                 SELECT 'komentar', idobjave, idkorisnika, datum FROM komentar) n
           JOIN objava o ON o.idobjave = n.idobjave
           JOIN korisnik k ON k.idkorisnika = n.idkorisnika
           WHERE o.idkorisnika = %s AND n.idkorisnika <> o.idkorisnika
           ORDER BY n.datum DESC LIMIT 30""",
        (idkorisnika,),
    )


# ---------- KOMENTARI ----------
def list_comments(idobjave: int) -> list[dict]:
    return _all(
        """SELECT c.idkomentara, c.tekst, c.datum, k.korisnickoime
           FROM komentar c JOIN korisnik k ON k.idkorisnika = c.idkorisnika
           WHERE c.idobjave = %s ORDER BY c.datum, c.idkomentara""",
        (idobjave,),
    )


def create_comment(idobjave: int, idkorisnika: int, tekst: str) -> dict | None:
    return _one(
        "INSERT INTO komentar (idobjave, idkorisnika, tekst) VALUES (%s, %s, %s) RETURNING idkomentara",
        (idobjave, idkorisnika, tekst),
    )