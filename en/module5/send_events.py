"""Test script for lesson 5-4: sends three signed emails to the webhook."""
import json
import urllib.request

from module5.webhook import sign

EMAILS = [
    {"id": "m-001", "sender": "purchasing@acerosbajio.example", "subject": "Quote",
     "body": "Good morning, RFC ABA010101AA1. I need 50 VAL-200 and 20 COD-200."},
    {"id": "m-002", "sender": "warehouse@montajesoccidente.example", "subject": "Pipe price",
     "body": "RFC MOC020202BB2. 12 lengths of schedule 40 two-inch pipe."},
    {"id": "m-003", "sender": "new@customer.example", "subject": "Info",
     "body": "Hi, I'd like a price for 5 pressure gauges."},
]
for e in EMAILS:
    body = json.dumps(e).encode()
    req = urllib.request.Request("http://127.0.0.1:8001/events/email", data=body,
                                 headers={"Content-Type": "application/json", "x-signature": sign(body)})
    print(e["id"], urllib.request.urlopen(req).read().decode())
