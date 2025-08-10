from fastapi import FastAPI, HTTPException, Query, status, Depends
from fastapi_pagination import Page, add_pagination, paginate
from fastapi_pagination.bases import AbstractPage
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine, exc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional, List

DATABASE_URL = "sqlite:///./test.db" #banco temp

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

app = FastAPI(title="API Academia Crossfit")

# Modelo DB
class AthleteDB(Base):
    __tablename__ = "athletes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, index=True)
    cpf = Column(String, unique=True, index=True)
    centro_treinamento = Column(String)
    categoria = Column(String)

Base.metadata.create_all(bind=engine)

# Schemas Pydantic
class AthleteBase(BaseModel):
    nome: str
    cpf: str
    centro_treinamento: str
    categoria: str

class AthleteCreate(AthleteBase):
    pass

class AthleteResponse(BaseModel):
    nome: str
    centro_treinamento: str
    categoria: str

    class Config:
        orm_mode = True

# Dependency para pegar a sessão DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Criar atleta
@app.post("/athletes/", response_model=AthleteBase)
def create_athlete(athlete: AthleteCreate, db: Session = Depends(get_db)):
    new_athlete = AthleteDB(**athlete.dict())
    try:
        db.add(new_athlete)
        db.commit()
        db.refresh(new_athlete)
        return new_athlete
    except exc.IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=303,
            detail=f"Já existe um atleta cadastrado com o cpf: {athlete.cpf}"
        )

# Listar atletas com filtros por query params e paginação
@app.get("/athletes/", response_model=Page[AthleteResponse])
def list_athletes(
    nome: Optional[str] = Query(None),
    cpf: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(AthleteDB)
    if nome:
        query = query.filter(AthleteDB.nome.contains(nome))
    if cpf:
        query = query.filter(AthleteDB.cpf == cpf)
    return sqlalchemy_paginate(query)

add_pagination(app)
