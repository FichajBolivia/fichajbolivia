from fastapi import FastAPI, Request, Response
import requests
import os
import time
import unicodedata

app = FastAPI()

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "PabloCalle123")

# Memoria temporal para no repetir el saludo al mismo usuario
ultimos_saludos = {}
TIEMPO_COOLDOWN = 7200  # 2 horas en segundos

# Botones rápidos de Messenger
MENU_RAPIDO = [
    {"content_type": "text", "title": "Productos", "payload": "PRODUCTOS"},
    {"content_type": "text", "title": "Horarios", "payload": "HORARIOS"},
    {"content_type": "text", "title": "Ubicación", "payload": "UBICACION"},
    {"content_type": "text", "title": "Servicios", "payload": "SERVICIOS"},
    {"content_type": "text", "title": "Contacto", "payload": "CONTACTO"},
]


def normalizar(texto: str) -> str:
    """Convierte a minúsculas y quita tildes para mejorar la coincidencia."""
    texto = texto.lower().strip()
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def contiene_alguna(texto: str, palabras: list[str]) -> bool:
    return any(p in texto for p in palabras)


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
            for event in entry.get("messaging", []):
                mensaje = event.get("message", {})

                # Ignorar mensajes enviados por la propia página
                if mensaje.get("is_echo"):
                    continue

                if "text" not in mensaje:
                    continue

                sender_id = event["sender"]["id"]
                texto_limpio = normalizar(mensaje["text"])
                ahora = time.time()

                # 1. Respuestas por intención (prioridad sobre el saludo)
                if contiene_alguna(texto_limpio, ["horario", "hora", "abierto", "atienden", "abren", "cierran", "sabado", "domingo"]):
                    send_message(
                        sender_id,
                        "🕒 Horarios de atención - Ficha'J Bolivia:\n"
                        "• Lunes a viernes: 7:30 a 19:00\n"
                        "• Sábados: 8:00 a 16:00\n"
                        "• Domingos: Cerrado"
                    )

                elif contiene_alguna(texto_limpio, ["ubicacion", "direccion", "donde quedan", "donde estan", "llegar", "calle", "quijarro", "charcas"]):
                    send_message(
                        sender_id,
                        "📍 Ubicación:\n"
                        "Estamos en Santa Cruz de la Sierra, entre Calle Charcas y Calle Quijarro #287.\n"
                        "¡Te esperamos!"
                    )

                elif contiene_alguna(texto_limpio, ["producto", "repuesto", "componente", "resistencia", "capacitor", "condensador", "integrado", "transistor", "diodo", "venden", "tienen", "catalogo", "accesorio", "modulo", "sensor", "cable"]):
                    send_message(
                        sender_id,
                        "🔧 Productos en Ficha'J Bolivia:\n"
                        "Contamos con una amplia variedad de artículos:\n"
                        "• Componentes y repuestos electrónicos (resistencias, capacitores, integrados, etc.)\n"
                        "• Módulos, sensores, cables y accesorios en general\n"
                        "• Instrumentos de medición y herramientas\n"
                        "• ¡Y mucho más para tus proyectos y reparaciones!\n\n"
                        "Escríbenos el nombre o código exacto de lo que buscas y un asesor te confirma stock y precio."
                    )

                elif contiene_alguna(texto_limpio, ["instrumento", "multimetro", "tester", "osciloscopio", "medicion", "herramienta", "cautin"]):
                    send_message(
                        sender_id,
                        "📐 Disponemos de instrumentos de medición, herramientas y accesorios para taller y laboratorio.\n"
                        "¿Qué modelo o equipo específico necesitas?"
                    )

                elif contiene_alguna(texto_limpio, ["servicio", "ingenieria", "reparacion", "diseno", "proyecto", "soporte", "tecnico"]):
                    send_message(
                        sender_id,
                        "⚡ Servicios de Ingeniería Electrónica:\n"
                        "Ofrecemos asesoramiento y servicios técnicos especializados.\n"
                        "Cuéntanos brevemente qué proyecto o necesidad tienes y te derivamos con nuestro equipo."
                    )

                elif contiene_alguna(texto_limpio, ["precio", "cuanto", "costo", "cotizacion", "cotizar", "proforma", "vale", "stock"]):
                    send_message(
                        sender_id,
                        "💰 Para darte un precio exacto y verificar disponibilidad, por favor envíanos:\n"
                        "1. Nombre o código del producto\n"
                        "2. Cantidad que necesitas\n\n"
                        "En un momento te respondemos con la cotización. También puedes enviarnos tu lista a: fichajbolivia@gmail.com"
                    )

                elif contiene_alguna(texto_limpio, ["correo", "email", "mail", "gmail", "telefono", "numero", "whatsapp", "celular", "llamar", "contacto"]):
                    send_message(
                        sender_id,
                        "📧 Para consultas o cotizaciones, escríbenos a nuestro correo oficial:\n"
                        "fichajbolivia@gmail.com\n\n"
                        "También puedes dejarnos tu mensaje aquí mismo y en breve te atendemos."
                    )

                elif contiene_alguna(texto_limpio, ["asesor", "humano", "persona", "atencion", "ayuda"]):
                    send_message(
                        sender_id,
                        "Un asesor de Ficha'J Bolivia se pondrá en contacto contigo en breve. Por favor, déjanos tu consulta detallada."
                    )

                elif contiene_alguna(texto_limpio, ["gracias", "muchas gracias", "genial", "perfecto", "listo", "ok", "chau", "adios"]):
                    send_message(
                        sender_id,
                        "¡Con gusto! Gracias por comunicarte con Ficha'J Bolivia. Cualquier otra consulta, estamos a tus órdenes."
                    )

                # 2. Saludo inteligente (solo si no lo saludamos en las últimas 2 horas)
                elif (ahora - ultimos_saludos.get(sender_id, 0)) > TIEMPO_COOLDOWN:
                    send_message(
                        sender_id,
                        "¡Hola! Gracias por comunicarte con Ficha'J Bolivia. "
                        "Por favor espere un minuto para atenderlo.\n\n"
                        "Mientras tanto, puedes tocar una opción rápida:",
                        quick_replies=MENU_RAPIDO
                    )
                    ultimos_saludos[sender_id] = ahora

    return {"status": "ok"}


def send_message(recipient_id: str, text: str, quick_replies: list | None = None):
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    message_body = {"text": text}
    if quick_replies:
        message_body["quick_replies"] = quick_replies

    payload = {
        "recipient": {"id": recipient_id},
        "message": message_body
    }
    requests.post(url, json=payload)
