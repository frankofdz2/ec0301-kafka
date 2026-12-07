from contextlib import closing
from comun import SENSORES, ahora, consumidor, mongo, persiste, registra

def main():
    with mongo() as m, closing(consumidor("telemetria-iot", "enriquecimiento-iot")) as c:
        for evento in c:
            entrada = evento.value
            ubicacion, responsable = SENSORES[entrada["sensor_id"]]
            dato = {**entrada, "ubicacion": ubicacion, "responsable": responsable,
                    "timestamp": ahora()}
            persiste(m, "telemetria_enriquecida", evento, dato)
            c.commit()
            registra("GUARDADO telemetria_enriquecida", dato)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
