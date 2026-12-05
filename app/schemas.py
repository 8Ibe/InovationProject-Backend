from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

MAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class KorisnikIn(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=MAIL)
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str = Field(min_length=8, max_length=128)


class KorisnikUpdate(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=MAIL)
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
    avatar: str | None = None


class AvatarIn(BaseModel):
    avatar: str | None = Field(default=None, max_length=500, pattern=r"^https://")


class KorisnikLogin(BaseModel):
    korisnickoime: str
    lozinka: str


Trka = Literal["5K", "10K", "Polumaraton", "Maraton"]


class PostIn(BaseModel):
    idkorisnika: int
    naziv: str = Field(min_length=1, max_length=80)
    opis: str = Field(min_length=1, max_length=500)
    slika: str | None = None
    trka: Trka | None = None


class PostOut(BaseModel):
    idobjave: int
    idkorisnika: int
    naziv: str
    opis: str
    slika: str | None = None
    trka: str | None = None
    datum: datetime


class FeedOut(PostOut):
    korisnickoime: str
    ime: str
    prezime: str
    avatar: str | None = None
    broj_lajkova: int
    broj_komentara: int
    lajkovano: bool


class LajkIn(BaseModel):
    idkorisnika: int


class KomentarIn(BaseModel):
    idkorisnika: int
    tekst: str = Field(min_length=1, max_length=300)


class KomentarOut(BaseModel):
    idkomentara: int
    korisnickoime: str
    tekst: str
    datum: datetime