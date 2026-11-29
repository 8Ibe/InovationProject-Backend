from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class DronIn(BaseModel):
    model: str = Field(min_length=1, max_length=40, examples=["ICW-453-WW"])
    proizvodjac: str = Field(min_length=1, max_length=40, examples=["DJI"])
    datumnabavke: date | None = Field(default=None, examples=["2026-03-15"])
    status: int = Field(default=0, ge=0, le=2, description="0 = slobodan, 1 = na misiji, 2 = u kvaru")


class DronOut(DronIn):
    dronid: int


class KorisnikIn(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str = Field(min_length=8, max_length=128)


class KorisnikUpdate(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str | None = Field(default=None, min_length=8, max_length=128, description="Ostavi prazno da lozinka ostane ista")
    uloga: Literal["korisnik", "admin"] = "korisnik"


class KorisnikOut(BaseModel):
    idkorisnika: int
    ime: str
    prezime: str
    mail: str
    korisnickoime: str
    uloga: str

class KorisnikLogin(BaseModel):
    korisnickoime: str
    lozinka: str