from datetime import date

from pydantic import BaseModel, Field


class DronIn(BaseModel):
    """Ono što klijent šalje kad pravi/menja drona."""
    model: str = Field(min_length=1, max_length=40, examples=["ICW-453-WW"])
    proizvodjac: str = Field(min_length=1, max_length=40, examples=["DJI"])
    datumnabavke: date | None = Field(default=None, examples=["2026-03-15"])
    status: int = Field(default=0, ge=0, le=2, description="0 = slobodan, 1 = na misiji, 2 = u kvaru")


class DronOut(DronIn):
    """Ono što server vraća: isto kao ulaz + ID koji dodeljuje baza."""
    dronid: int