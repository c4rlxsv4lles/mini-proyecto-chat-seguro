import requests
import sqlite3
import time
import threading

API_URL = "http://127.0.0.1:8000"

def init_db():
    """Inicializa la base de datos SQLite."""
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

def send_message(sender, plaintext):
    """Cifra, firma y guarda el mensaje en la base de datos."""
    # 1. Cifrar mediante /confidentiality/encrypt
    enc_res = requests.post(f"{API_URL}/confidentiality/encrypt", json={"message": plaintext})
    if enc_res.status_code != 200:
        print("\n[Error] No se pudo cifrar el mensaje.")
        return
    ciphertext = enc_res.json()["ciphertext"]

    # 2. Firmar mediante /integrity/sign
    sign_res = requests.post(f"{API_URL}/integrity/sign", json={"message": plaintext})
    if sign_res.status_code != 200:
        print("\n[Error] No se pudo firmar el mensaje.")
        return
    signature = sign_res.json()["signature"]

    # 3. Guardar en SQLite
    conn = sqlite3.connect('chat.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO messages (sender, ciphertext, signature) VALUES (?, ?, ?)',
        (sender, ciphertext, signature)
    )
    conn.commit()
    conn.close()

def poll_messages():
    """Lee y verifica mensajes continuamente desde la base de datos."""
    last_id = 0
    while True:
        conn = sqlite3.connect('chat.db')
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, sender, ciphertext, signature, timestamp FROM messages WHERE id > ? ORDER BY id ASC',
            (last_id,)
        )
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            msg_id, sender, ciphertext, signature, timestamp = row
            last_id = msg_id

            print(f"\n----------------------------------------")
            print(f"Mensaje de: {sender} ({timestamp})")
            
            # Requisito: Muestra inicialmente "No verificado"
            print("Estado: No verificado")

            # Descifrar el mensaje
            dec_res = requests.post(f"{API_URL}/confidentiality/decrypt", json={"ciphertext": ciphertext})
            if dec_res.status_code == 200:
                plaintext = dec_res.json()["plaintext"]

                # Verificar integridad
                ver_res = requests.post(f"{API_URL}/integrity/verify", json={"message": plaintext, "signature": signature})
                is_valid = ver_res.json().get("valid", False)

                # Requisito: Si la firma es válida, cambia el estado
                if is_valid:
                    print("Estado: Mensaje verificado")
                else:
                    print("Estado: ADVERTENCIA - Mensaje alterado/inválido")

                # Mostrar únicamente el texto descifrado
                print(f"Texto: {plaintext}")
            else:
                print("Error: No se pudo descifrar el mensaje.")
            print(f"----------------------------------------\n> ", end="")

        time.sleep(1.5)

if __name__ == "__main__":
    init_db()
    username = input("Ingresa tu usuario: ")

    # Hilo para lectura en segundo plano
    listener = threading.Thread(target=poll_messages, daemon=True)
    listener.start()

    print(f"\n¡Hola {username}! Escribe un mensaje y presiona Enter:")
    while True:
        msg = input("> ")
        if msg.lower() == 'salir':
            break
        if msg.strip():
            send_message(username, msg)