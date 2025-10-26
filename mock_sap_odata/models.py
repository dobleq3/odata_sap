from pydantic import BaseModel
from typing import List

class Metrica(BaseModel):
    ID: str
    Nombre: str
    Valor: float
    Unidad: str
    Fecha: str

class ODataResponse(BaseModel):
    d: dict
