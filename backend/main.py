import hashlib
import os
from typing import Optional

import requests
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Double, Text, TIMESTAMP, ForeignKey, Enum, text
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# Configuración de conexión a MySQL (se puede cambiar con la variable de entorno DATABASE_URL)
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost/asistencia_gps")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI(title="Pase de Lista con GPS")

# Habilitar CORS para peticiones desde Flutter
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- MODELOS SQLALCHEMY ---
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(32), nullable=False)
    # Reto 3 (opcional): rol del usuario
    role = Column(Enum("admin", "student"), nullable=False, server_default="student")


class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    latitude = Column(Double, nullable=False)
    longitude = Column(Double, nullable=False)
    address = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


Base.metadata.create_all(bind=engine)


# --- MODELOS PYDANTIC ---
class RegisterModel(BaseModel):
    username: str
    password: str


class LoginModel(BaseModel):
    username: str
    password: str


class AttendanceModel(BaseModel):
    user_id: int
    latitude: float
    longitude: float


# --- UTILIDADES ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def md5_hash(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def get_address_from_nominatim(lat: float, lon: float) -> str:
    url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
    headers = {"User-Agent": "FlutterAttendanceApp/1.0"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("display_name", "Dirección no encontrada")
    except Exception:
        pass
    return "Error al consultar la dirección"


# --- ENDPOINTS ---
@app.post("/register/")
def register(user: RegisterModel, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="El usuario ya existe")

    new_user = User(username=user.username, password=md5_hash(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Usuario registrado exitosamente", "user_id": new_user.id, "role": new_user.role}


@app.post("/login/")
def login(user: LoginModel, db: Session = Depends(get_db)):
    hashed_pw = md5_hash(user.password)
    db_user = db.query(User).filter(User.username == user.username, User.password == hashed_pw).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    return {"message": "Login exitoso", "user_id": db_user.id, "username": db_user.username, "role": db_user.role}


@app.post("/attendance/")
def register_attendance(data: AttendanceModel, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    address = get_address_from_nominatim(data.latitude, data.longitude)

    new_record = Attendance(
        user_id=data.user_id,
        latitude=data.latitude,
        longitude=data.longitude,
        address=address,
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return {
        "message": "Asistencia registrada",
        "address": address,
        "latitude": data.latitude,
        "longitude": data.longitude,
    }


# --- RETO 1: HISTORIAL DE ASISTENCIAS ---
# GET /attendance/?user_id=1
#   - Un alumno (student) recibe solo sus registros.
#   - Un administrador (admin) recibe los registros de todos los usuarios (Reto 3).
@app.get("/attendance/")
def attendance_history(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    query = db.query(Attendance, User.username).join(User, Attendance.user_id == User.id)
    if user.role != "admin":
        query = query.filter(Attendance.user_id == user_id)
    records = query.order_by(Attendance.created_at.desc(), Attendance.id.desc()).all()

    return [
        {
            "id": a.id,
            "user_id": a.user_id,
            "username": username,
            "latitude": a.latitude,
            "longitude": a.longitude,
            "address": a.address,
            "created_at": a.created_at.strftime("%Y-%m-%d %H:%M:%S") if a.created_at else None,
        }
        for a, username in records
    ]
