from fastapi import FastAPI, Request, Response
import requests
import os
import time

app = FastAPI()

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "PabloCalle123")

# Memoria temporal para no repetir el saludo al mismo usuario
# Guarda: { "id_usuario": timestamp_ultimo_saludo }
ultimos_saludos = {}
# Tiempo de espera antes de volver a saludar (en segundos). 7200 = 2 horas
TIEMPO_COOLDOWN = 7200

@app.get("/")
def home():
    return {"status": "Bot Ficha'J Bolivia activo 24/7"}

@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    return Response(content="Token inválido", status_code=403)

@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                # Ignorar ecos (mensajes enviados por tu propia página)
                if messaging_event.get("message", {}).get("is_echo"):
                    continue

                if "message" in messaging_event and "text" in messaging_event["message"]:
                    sender_id = messaging_event["sender"]["id"]
                    user_text = messaging_event["message"]["text"].lower()
                    ahora = time.time()

                    # Verificar si ya saludamos a este usuario hace poco
                    ultimo = ultimos_saludos.get(sender_id, 0)
                    if ahora - ultimo > TIEMPO_COOLDOWN:
                        reply = (
                            "¡Hola! Gracias por comunicarte con Ficha'J Bolivia. "
                            "Por favor espere un minuto para atenderlo."
                        )
                        send_messenger_message(sender_id, reply)
                        ultimos_saludos[sender_id] = ahora

                    # Respuestas rápidas opcionales (si el usuario pregunta algo puntual)
                    elif "horario" in user_text:
                        send_messenger_message(
                            sender_id,
                            "Nuestro horario de atención es de lunes a viernes de 9:00 a 18:00."
                        )
                    elif "ubicacion" in user_text or "ubicación" in user_text or "direccion" in user_text:
                        send_messenger_message(
                            sender_id,
                            "En un momento te enviamos nuestra ubicación exacta y cómo llegar."
                        )

    return {"status": "ok"}

def send_messenger_message(recipient_id: str, text: str):
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }
    requests.post(url, json=payload)
