import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from dotenv import dotenv_values
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app import db
from app.schemas import (
    AvatarIn, FeedOut, KomentarIn, KomentarOut, KorisnikIn, KorisnikLogin, KorisnikOut,
    KorisnikUpdate, LajkIn, PostIn, PostOut,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Inovativni projekat",
    description="Bekend CRUD + Supabase PostgreSQL",
    version="0.1.0",
    lifespan=lifespan,
)

raw_origins = os.getenv(
    "ALLOWED_ORIGINS",
    "http://127.0.0.1:5500,http://localhost:5500,http://localhost:3000,"
    "https://roborootsinovation.vercel.app,https://roboroots-ten.vercel.app,"
    "https://mara-talk-frontend.vercel.app",
)
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

KORISNIK_NOT_FOUND = "Ne postoji taj korisnik."
ZAUZETO = "Korisnik sa tim mailom ili korisničkim imenom već postoji."


# ---------- KORISNIK ----------
@app.post("/korisnici", response_model=KorisnikOut, status_code=201, tags=["korisnici"])
def create_korisnik(korisnik: KorisnikIn):
    try:
        return db.create_user(korisnik.ime, korisnik.prezime, korisnik.mail,
                              korisnik.korisnickoime, korisnik.lozinka, "korisnik")
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail=ZAUZETO)


@app.get("/korisnici", response_model=list[KorisnikOut], tags=["korisnici"])
def list_korisnici():
    return db.list_users()


@app.get("/korisnici/{idkorisnika}", response_model=KorisnikOut, tags=["korisnici"])
def get_korisnik(idkorisnika: int):
    korisnik = db.get_user(idkorisnika)
    if korisnik is None:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return korisnik


@app.put("/korisnici/{idkorisnika}", response_model=KorisnikOut, tags=["korisnici"])
def update_korisnik(idkorisnika: int, korisnik: KorisnikUpdate):
    try:
        updated = db.update_user(idkorisnika, korisnik.ime, korisnik.prezime, korisnik.mail,
                                 korisnik.korisnickoime, korisnik.lozinka, korisnik.uloga)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail=ZAUZETO)
    if updated is None:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return updated


@app.put("/korisnici/{idkorisnika}/avatar", response_model=KorisnikOut, tags=["korisnici"])
def update_avatar(idkorisnika: int, data: AvatarIn):
    korisnik = db.set_avatar(idkorisnika, data.avatar)
    if korisnik is None:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return korisnik


@app.delete("/korisnici/{idkorisnika}", status_code=204, tags=["korisnici"])
def delete_korisnik(idkorisnika: int):
    try:
        deleted = db.delete_user(idkorisnika)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Korisnik ne moze da se obrise.")
    if not deleted:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return Response(status_code=204)


@app.post("/login", response_model=KorisnikOut, tags=["korisnici"])
def login_korisnik(data: KorisnikLogin):
    korisnik = db.authenticate_user(data.korisnickoime, data.lozinka)
    if not korisnik:
        raise HTTPException(status_code=401, detail="Pogrešno korisničko ime ili lozinka.")
    return korisnik


# ---------- OBJAVE ----------
@app.post("/posts", response_model=PostOut, status_code=201, tags=["postovi"])
def create_post(objava: PostIn):
    try:
        return db.create_post(objava.idkorisnika, objava.naziv, objava.opis, objava.slika, objava.trka)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Objava nije sačuvana.")


@app.get("/posts", response_model=list[FeedOut], tags=["postovi"])
def get_feed(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    korisnik: int = 0,
    autor: int | None = None,
):
    return db.list_feed(limit, offset, korisnik, autor)


@app.delete("/posts/{idobjave}", status_code=204, tags=["postovi"])
def delete_post(idobjave: int, idkorisnika: int):
    if not db.delete_post(idobjave, idkorisnika):
        raise HTTPException(status_code=404, detail="Objava ne postoji ili nije tvoja.")
    return Response(status_code=204)


@app.post("/posts/{idobjave}/lajk", tags=["postovi"])
def like_post(idobjave: int, data: LajkIn):
    try:
        return db.toggle_like(idobjave, data.idkorisnika)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=404, detail="Objava ili korisnik ne postoji.")


@app.get("/posts/{idobjave}/komentari", response_model=list[KomentarOut], tags=["komentari"])
def get_comments(idobjave: int):
    return db.list_comments(idobjave)


@app.post("/posts/{idobjave}/komentari", status_code=201, tags=["komentari"])
def add_comment(idobjave: int, data: KomentarIn):
    try:
        return db.create_comment(idobjave, data.idkorisnika, data.tekst.strip())
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Komentar nije sačuvan.")


# ---------- NOTIFIKACIJE ----------
@app.get("/notifikacije/{idkorisnika}", tags=["notifikacije"])
def get_notifications(idkorisnika: int):
    return db.list_notifications(idkorisnika)


# ---------- SLIKE ----------
TIPOVI = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
MAX_SLIKA = 5 * 1024 * 1024
ENV_PUTANJA = Path(__file__).resolve().parent.parent / ".env"


@app.post("/upload", status_code=201, tags=["slike"])
async def upload_slika(request: Request):
    tip = request.headers.get("content-type", "")
    if tip not in TIPOVI:
        raise HTTPException(status_code=415, detail="Dozvoljene su JPG, PNG i WEBP slike.")
    sadrzaj = await request.body()
    if not sadrzaj or len(sadrzaj) > MAX_SLIKA:
        raise HTTPException(status_code=413, detail="Slika mora biti manja od 5 MB.")

    # cita .env direktno, pri svakom uploadu
    env = dotenv_values(ENV_PUTANJA, encoding="utf-8-sig")
    url = env.get("SUPABASE_URL")
    kljuc = env.get("SUPABASE_SECRET_KEY") or env.get("SUPABASE_SERVICE_ROLE_KEY") or env.get("SUPABASE_KEY")
    try:
        from supabase import create_client
    except ImportError:
        raise HTTPException(status_code=503, detail="Instaliraj biblioteku: pip install supabase")
    fali = [ime for ime, v in (("SUPABASE_URL", url), ("SUPABASE_SECRET_KEY", kljuc)) if not v]
    if fali:
        raise HTTPException(status_code=503, detail=f"Fali: {', '.join(fali)}. Fajl {ENV_PUTANJA} sadrži: {', '.join(env) or 'ništa'}")

    try:
        bucket = create_client(url, kljuc).storage.from_("objave")
        putanja = f"{uuid.uuid4()}.{TIPOVI[tip]}"
        bucket.upload(path=putanja, file=sadrzaj, file_options={"content-type": tip})
        return {"url": bucket.get_public_url(putanja)}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Supabase greška: {e}")
