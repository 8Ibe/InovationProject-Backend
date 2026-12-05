from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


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


class PostIn(BaseModel):
    idkorisnika: int
    naziv: str = Field(min_length=1)
    opis: str = Field(min_length=1)
    slika: str | None = None

class PostOut(PostIn):
    idobjave: int
    datum: datetime


class FeedOut(PostOut):
    korisnickoime: str