import argparse
import json
import os
import random
from datetime import datetime, timezone

from kafka import KafkaConsumer, KafkaProducer
from pymongo import MongoClient

BROKER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:19092")
MONGO = os.getenv("MONGO_URI", "mongodb://localhost:27028")
SENSORES = {
    "S-01": ("Invernadero Norte", "Ana"),
    "S-02": ("Invernadero Sur", "Pedro"),
    "S-03": ("Almacén Semillas", "Laura"),
    "S-04": ("Zona de Cuarentena", "Marc"),
}

def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")

def lectura():
    return {"sensor_id": random.choice(tuple(SENSORES)),
            "temperatura": round(random.uniform(15, 38), 2)}

def codifica(x):
    return json.dumps(x, ensure_ascii=False).encode("utf-8")

def productor():
    return KafkaProducer(bootstrap_servers=BROKER, acks="all",
                         key_serializer=str.encode, value_serializer=codifica)

def consumidor(tema, grupo):
    return KafkaConsumer(tema, bootstrap_servers=BROKER, group_id=grupo,
                         auto_offset_reset="earliest", enable_auto_commit=False,
                         value_deserializer=lambda b: json.loads(b.decode("utf-8")))

def publica(p, tema, dato):
    return p.send(tema, key=dato["sensor_id"], value=dato).get(timeout=15)

def registra(etiqueta, dato, **extra):
    print(etiqueta, json.dumps({**dato, **extra}, ensure_ascii=False), flush=True)

def opciones():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cantidad", type=int, default=0, help="0: continuo")
    args = parser.parse_args()
    if args.cantidad < 0:
        parser.error("--cantidad debe ser mayor o igual a cero")
    return args

def persiste(cliente, coleccion, evento, dato):
    # Una relectura del mismo offset no crea un duplicado en MongoDB.
    identificador = f"{evento.topic}:{evento.partition}:{evento.offset}"
    cliente.invernadero[coleccion].update_one(
        {"_id": identificador}, {"$setOnInsert": dato}, upsert=True)

def mongo():
    cliente = MongoClient(MONGO, serverSelectionTimeoutMS=8000)
    cliente.admin.command("ping")
    return cliente
