import sqlite3

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response

from app import db
from app.schemas import DronIn, DronOut


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Inovativni projekat",
    description="Bekend CRUD + SQLite",
    version="0.0.1",
    lifespan=lifespan,
)

DRON_NOT_FOUND = "Nema takvog drona."


def _datum(d) -> str | None:
    return d.isoformat() if d else None


# ---------- C: CREATE ----------
@app.post("/dronovi", response_model=DronOut, status_code=201, tags=["dronovi"])
def create_dron(dron: DronIn):
    try:
        return db.create_drone(dron.model, dron.proizvodjac, _datum(dron.datumnabavke), dron.status)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron sa tim modelom već postoji.")


# ---------- R: READ ----------
@app.get("/dronovi", response_model=list[DronOut], tags=["dronovi"])
def list_dronovi():
    return db.list_drones()


@app.get("/dronovi/{dronid}", response_model=DronOut, tags=["dronovi"])
def get_dron(dronid: int):
    dron = db.get_drone(dronid)
    if dron is None:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return dron


# ---------- U: UPDATE ----------
@app.put("/dronovi/{dronid}", response_model=DronOut, tags=["dronovi"])
def update_dron(dronid: int, dron: DronIn):
    try:
        updated = db.update_drone(dronid, dron.model, dron.proizvodjac, _datum(dron.datumnabavke), dron.status)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron sa tim modelom već postoji.")
    if updated is None:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return updated


# ---------- D: DELETE ----------
@app.delete("/dronovi/{dronid}", status_code=204, tags=["dronovi"])
def delete_dron(dronid: int):
    try:
        deleted = db.delete_drone(dronid)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Dron se koristi u nekoj misiji, ne može da se obriše.")
    if not deleted:
        raise HTTPException(status_code=404, detail=DRON_NOT_FOUND)
    return Response(status_code=204)