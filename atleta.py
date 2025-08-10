from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="API Academia Crossfit")

# Modelo do atleta
class Athlete(BaseModel):
    id: int
    name: str
    age: int
    level: str  # ex: iniciante, intermediário, avançado

# "Banco de dados" simples em memória
athletes_db = []

# Criar um novo atleta
@app.post("/athletes/", response_model=Athlete)
async def create_athlete(athlete: Athlete):
    # Verifica se já existe atleta com o mesmo id
    for a in athletes_db:
        if a.id == athlete.id:
            raise HTTPException(status_code=400, detail="Atleta já existe")
    athletes_db.append(athlete)
    return athlete

# Listar todos os atletas
@app.get("/athletes/", response_model=List[Athlete])
async def list_athletes():
    return athletes_db

# Buscar atleta por id
@app.get("/athletes/{athlete_id}", response_model=Athlete)
async def get_athlete(athlete_id: int):
    for athlete in athletes_db:
        if athlete.id == athlete_id:
            return athlete
    raise HTTPException(status_code=404, detail="Atleta não encontrado")
