import hashlib
import hmac
import os
import random
import sqlite3

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from cryptography.fernet import Fernet, InvalidToken

app = FastAPI(
    title="CIA Triad Demo API",
    description="API para demostración de Confidencialidad, Integridad y BD para el Chat.",
    version="1.0.0",
)

# Permitir conexiones desde cualquier navegador (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ENCRYPTION_KEY = Fernet.generate_key()
_cipher = Fernet(ENCRYPTION_KEY)
SIGNING_KEY = os.urandom(32)

# Inicializar Base de Datos SQLite
def init_db():
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            ciphertext TEXT NOT NULL,
            signature TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- CONFIDENTIALITY ---
class EncryptRequest(BaseModel):
    message: str

class EncryptResponse(BaseModel):
    ciphertext: str

class DecryptRequest(BaseModel):
    ciphertext: str

class DecryptResponse(BaseModel):
    plaintext: str

@app.post("/confidentiality/encrypt", response_model=EncryptResponse, tags=["Confidentiality"])
def encrypt(payload: EncryptRequest):
    token = _cipher.encrypt(payload.message.encode())
    return EncryptResponse(ciphertext=token.decode())

@app.post("/confidentiality/decrypt", response_model=DecryptResponse, tags=["Confidentiality"])
def decrypt(payload: DecryptRequest):
    try:
        plaintext = _cipher.decrypt(payload.ciphertext.encode())
    except InvalidToken:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid ciphertext or wrong key — access denied.",
        )
    return DecryptResponse(plaintext=plaintext.decode())

# --- INTEGRITY ---
class SignRequest(BaseModel):
    message: str

class SignResponse(BaseModel):
    message: str
    signature: str

class VerifyRequest(BaseModel):
    message: str
    signature: str

class VerifyResponse(BaseModel):
    valid: bool

def _sign(message: str) -> str:
    return hmac.new(SIGNING_KEY, message.encode(), hashlib.sha256).hexdigest()

@app.post("/integrity/sign", response_model=SignResponse, tags=["Integrity"])
def sign(payload: SignRequest):
    return SignResponse(message=payload.message, signature=_sign(payload.message))

@app.post("/integrity/verify", response_model=VerifyResponse, tags=["Integrity"])
def verify(payload: VerifyRequest):
    expected = _sign(payload.message)
    is_valid = hmac.compare_digest(expected, payload.signature)
    return VerifyResponse(valid=is_valid)

# --- BASE DE DATOS (ENDPOINT PARA CLIENTE WEB) ---
class SaveMessageRequest(BaseModel):
    sender: str
    ciphertext: str
    signature: str

@app.post("/db/messages", tags=["Database"])
def save_message(payload: SaveMessageRequest):
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO messages (sender, ciphertext, signature) VALUES (?, ?, ?)',
        (payload.sender, payload.ciphertext, payload.signature)
    )
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.get("/db/messages", tags=["Database"])
def get_messages():
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, sender, ciphertext, signature, timestamp FROM messages ORDER BY id ASC')
    rows = cursor.fetchall()
    conn.close()
    return [
        {"id": r[0], "sender": r[1], "ciphertext": r[2], "signature": r[3], "timestamp": r[4]}
        for r in rows
    ]