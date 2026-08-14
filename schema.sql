-- ============================================================
-- SCRIPT DE CREACIÓN DE BASE DE DATOS - CHAT SEGURO (CIA API)
-- Motor: SQLite
-- ============================================================

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT NOT NULL,
    ciphertext TEXT NOT NULL,
    signature TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);