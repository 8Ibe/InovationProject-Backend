from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
import psycopg

from app import db
from app.schemas import DronIn, DronOut, KorisnikIn, KorisnikOut, KorisnikUpdate, KorisnikLogin


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Inovativni projekat",
    description="Bekend CRUD + Supabase PostgreSQL",
    version="0.0.1",
    lifespan=lifespan,
)

raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000, https://roborootsinovation.vercel.app, https://roboroots-ten.vercel.app")
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DRON_NOT_FOUND = "Nema takvog drona."
KORISNIK_NOT_FOUND = "Ne postoji taj korisnik."


def _datum(d) -> str | None:
    return d.isoformat() if d else None


# ---------- DRON ----------
@app.post("/dronovi", response_model=DronOut, status_code=201, tags=["dronovi"])
def create_dron(dron: DronIn):
    try:
        return db.create_drone(dron.model, dron.proizvodjac, _datum(dron.datumnabavke), dron.status)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron sa tim modelom već postoji.")


@app.get("/dronovi", response_model=list[DronOut], tags=["dronovi"])
def list_dronovi():
    return db.list_drones()


@app.get("/dronovi/{dronid}", response_model=DronOut, tags=["dronovi"])
def get_dron(dronid: int):
    dron = db.get_drone(dronid)
    if dron is None:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return dron


@app.put("/dronovi/{dronid}", response_model=DronOut, tags=["dronovi"])
def update_dron(dronid: int, dron: DronIn):
    try:
        updated = db.update_drone(dronid, dron.model, dron.proizvodjac, _datum(dron.datumnabavke), dron.status)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron sa tim modelom već postoji.")
    if updated is None:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return updated


@app.delete("/dronovi/{dronid}", status_code=204, tags=["dronovi"])
def delete_dron(dronid: int):
    try:
        deleted = db.delete_drone(dronid)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron se koristi u nekoj misiji, ne može da se obriše.")
    if not deleted:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return Response(status_code=204)


# ---------- KORISNIK ----------
@app.post("/korisnici", response_model=KorisnikOut, status_code=201, tags=["korisnici"])
def create_korisnik(korisnik: KorisnikIn):
    try:
        return db.create_user(
            korisnik.ime,
            korisnik.prezime,
            korisnik.mail,
            korisnik.korisnickoime,
            korisnik.lozinka,
            "korisnik",
        )
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Korisnik sa tim mailom ili korisničkim imenom već postoji.")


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
    postojeći = db.get_user(idkorisnika)
    if postojeći is None:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)

    nova_lozinka = korisnik.lozinka if korisnik.lozinka is not None else postojeći["lozinka"]

    try:
        updated = db.update_user(
            idkorisnika,
            korisnik.ime,
            korisnik.prezime,
            korisnik.mail,
            korisnik.korisnickoime,
            nova_lozinka,
            korisnik.uloga,
        )
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Korisnik sa tim mailom ili korisničkim imenom već postoji.")
    if updated is None:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return updated


@app.delete("/korisnici/{idkorisnika}", status_code=204, tags=["korisnici"])
def delete_korisnik(idkorisnika: int):
    try:
        deleted = db.delete_user(idkorisnika)
    except psycopg.IntegrityError:
        raise HTTPException(status_code=409, detail="Korisnik ne moze da se obrise.")
    if not deleted:
        raise HTTPException(status_code=404, detail=KORISNIK_NOT_FOUND)
    return Response(status_code=204)



@app.post("/login", response_model=KorisnikLogin, tags=["korisnici"])
def login_korisnik(data: KorisnikLogin):
    korisnik = db.authenticate_user(data.korisnickoime, data.lozinka)

    if not korisnik:
        raise HTTPException(
            status_code=401, detail="Pogrešno korisničko ime ili lozinka."
        )

    return korisnik