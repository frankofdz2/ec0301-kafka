import json
import sys
from pathlib import Path
from comun import SENSORES, mongo

destino = Path(sys.argv[1])
with mongo() as cliente:
    db = cliente.invernadero
    enriquecida = list(db.telemetria_enriquecida.find({}, {"_id": 0}).sort("timestamp", -1))
    alertas = list(db.alertas_temperatura.find({}, {"_id": 0}).sort("temperatura", 1))
for datos, nombre in [(enriquecida, "telemetria_enriquecida"), (alertas, "alertas_temperatura")]:
    (destino / f"{nombre}.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"invernadero.{nombre}: {len(datos)} documento(s)")
assert len(enriquecida) >= 10, "Se necesitan al menos 10 documentos."
assert all((d["ubicacion"], d["responsable"]) == SENSORES[d["sensor_id"]] for d in enriquecida)
assert alertas, "No se produjo ninguna alerta."
assert all(d["temperatura"] > 30 for d in alertas), "Se encontró una temperatura <= 30."
print(f"Documentos de alerta con temperatura <= 30 C: 0 / {len(alertas)}")
print(f"Temperatura mínima de alerta: {alertas[0]['temperatura']:.2f} C")
