# Práctica: Chat Seguro con Cifrado y Verificación de Integridad

Aplicación de chat seguro cliente-servidor basada en la **CIA API (FastAPI)** y **SQLite**. Soporta interacción mediante cliente de consola (Python) e interfaz web interactiva (**HTML/JS**).

---

## Estructura del Proyecto

* **`cia_api.py`**: Servidor FastAPI que provee servicios de cifrado, firma y gestión de la BD.
* **`index.html`**: Cliente web interactivo para chatear desde el navegador en tiempo real.
* **`chat_client.py`**: Cliente de consola alternativo (Python).
* **`schema.sql`**: Script DDL para la estructura de la base de datos.
* **`chat.db`**: Base de datos SQLite generada automáticamente.

---

## Requisitos e Instalación

### Requisitos Previos
* Python 3.8+ instalado.

### Instalación de Dependencias
Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
py -m pip install fastapi "uvicorn[standard]" cryptography==41.0.7 requests

---

🚀 Instrucciones de Ejecución
Paso 1: Iniciar el Servidor de la API
Ejecuta la API en la primera terminal:

Bash
py -m uvicorn cia_api:app --reload
La API estará activa en: http://127.0.0.1:8000

Paso 2: Probar el Chat
Opción A: Cliente Web (index.html) — Recomendado
Abre el archivo index.html en tu navegador (haciendo doble clic o con la extensión Live Server de VS Code).

Abre una segunda pestaña o ventana del navegador con index.html.

En la primera pestaña asigna el usuario Alice y en la segunda asigna Bob.

¡Envía mensajes entre ambas ventanas en tiempo real!

Opción B: Cliente de Consola (chat_client.py)
Abre dos terminales adicionales en VS Code.

En la Terminal 2 ejecuta:

Bash
py chat_client.py
(Ingresa como usuario Alice)

En la Terminal 3 ejecuta:

Bash
py chat_client.py
(Ingresa como usuario Bob)

🛡️ Flujo de Funcionamiento (Principios CIA)
Cifrado (Confidencialidad): Todo mensaje enviado pasa primero por POST /confidentiality/encrypt. En la base de datos se almacena únicamente el ciphertext.

Firma Digital (Integridad): El mensaje se firma mediante POST /integrity/sign, generando un hash HMAC-SHA256 almacenado junto al texto cifrado.

Persistencia: Los mensajes se guardan en la tabla messages de la base de datos chat.db.

Despliegue y Verificación:

Al leer un mensaje desde la BD, la interfaz despliega inicialmente la leyenda "No verificado".

La aplicación descifra el mensaje con POST /confidentiality/decrypt.

Se valida el texto plano con la firma almacenada usando POST /integrity/verify.

Si la respuesta es valid: true, la leyenda se actualiza automáticamente a "Mensaje verificado" y se muestra el texto plano.