"""Script de prueba de la lección 5-4: manda tres correos firmados al webhook."""
import json
import urllib.request

from modulo5.entrada import firmar

CORREOS = [
    {"id": "m-001", "remitente": "compras@acerosbajio.example", "asunto": "Cotización",
     "cuerpo": "Buen día, RFC ABA010101AA1. Necesito 50 VAL-200 y 20 COD-200."},
    {"id": "m-002", "remitente": "almacen@montajesoccidente.example", "asunto": "Precio tubo",
     "cuerpo": "RFC MOC020202BB2. 12 tramos de tubo cédula 40 de 2 pulgadas."},
    {"id": "m-003", "remitente": "nuevo@cliente.example", "asunto": "Info",
     "cuerpo": "Hola, quiero precio de 5 manómetros."},
]
for c in CORREOS:
    cuerpo = json.dumps(c).encode()
    req = urllib.request.Request("http://127.0.0.1:8001/eventos/correo", data=cuerpo,
                                 headers={"Content-Type": "application/json", "x-firma": firmar(cuerpo)})
    print(c["id"], urllib.request.urlopen(req).read().decode())
