from fastapi import FastAPI, Request, Response
import requests
import os

app = FastAPI()

# Estas variables las configuraremos de forma segura en Render
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mi_token_secreto_123")

# Ruta para mantener el servidor despierto con UptimeRobot
@app.get("/")
def home():
    return {"status": "Bot activo 24/7"}

# Verificación del Webhook que pide Meta
@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    return Response(content="Token inválido", status_code=403)

# Recepción de mensajes de Messenger
@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                if "message" in messaging_event and "text" in messaging_event["message"]:
                    sender_id = messaging_event["sender"]["id"]
                    user_text = messaging_event["message"]["text"].lower()

                    # Lógica básica de respuestas
                    if "hola" in user_text:
                        reply = "¡Hola! Soy tu asistente automático. Escribe 'info' o 'horario' para ayudarte."
                    elif "info" in user_text:
                        reply = "Aquí puedes poner la información principal de tu proyecto o servicio."
                    elif "horario" in user_text:
                        reply = "Atendemos de lunes a viernes de 9:00 a 18:00."
                    else:
                        reply = f"Recibí tu mensaje: '{user_text}'. Escribe 'hola' para ver las opciones."

                    send_messenger_message(sender_id, reply)

    return {"status": "ok"}

def send_messenger_message(recipient_id: str, text: str):
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }
    requests.post(url, json=payload)