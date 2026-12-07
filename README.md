# EC.03.01 · Kafka y procesamiento en tiempo real

IDIA-224 · Manejo Masivo de Datos · José Javier Moya Moya

## Flujo y scripts

| Actividad | Script | Función |
|---|---|---|
| 1 | `productor_iot.py` | Envía ID y temperatura a `telemetria-iot` cada 2 s. |
| 1 | `consumidor_iot.py` | Agrega ubicación, responsable y hora de recepción UTC; guarda en `invernadero.telemetria_enriquecida`. |
| 2 | `productor_sensor.py` | Envía ID, temperatura y hora UTC a `telemetria-bruta` cada segundo. |
| 2 | `filtro_alertas.py` | Consume telemetría y reenvía únicamente lecturas estrictamente mayores a 30 °C a `alertas-criticas`. |
| 2 | `consumidor_mongodb.py` | Lee alertas y las guarda en `invernadero.alertas_temperatura`. |
| 3 | `spark_conteo.py` | Calcula conteo acumulado por sensor con un disparador de 5 s. |
| 3 | `spark_ventana.py` | Calcula la media por sensor en ventanas de 30 s, con avance de 10 s, usando la hora del evento. |
| Aux. | `comun.py`, `spark_comun.py` | Conexión, serialización y configuración compartida. |

Kafka queda accesible solo desde la máquina local en `localhost:19092`, y MongoDB en `localhost:27028`. Los productores aceptan `--cantidad N`; sin ese argumento son continuos. MongoDB confirma la escritura antes de guardar el offset. Un identificador derivado de tópico, partición y offset evita volver a insertar ese mismo mensaje. El filtro no pretende implementar exactamente una vez entre tópicos: un reintento tras una caída puede duplicar una publicación. El conteo es acumulado; la segunda tabla resume ventanas que se solapan y por eso una lectura válida puede participar en varias.

## Arranque en PowerShell

Desde la carpeta del proyecto, con Docker Desktop iniciado en modo Linux y Python 3.12:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install kafka-python-ng==2.2.3 pymongo==4.10.1
```

En terminales separadas, ejecuta `.\.venv\Scripts\python.exe NOMBRE.py`: primero los consumidores y el filtro; luego los productores. Para una corrida acotada y comprobaciones en MongoDB, puedes usar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demostrar.ps1
```

Para ver Spark en tiempo real, usa dos terminales mientras se producen alertas. El lanzador usa la imagen Jupyter con Spark 4.3.0 / Scala 2.13 y su conector de la misma versión. La imagen está fijada por su digest para reproducir la misma versión. La primera ejecución resuelve las dependencias desde Maven Central.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ejecutar_spark.ps1 -Consulta conteo
powershell -NoProfile -ExecutionPolicy Bypass -File .\ejecutar_spark.ps1 -Consulta ventana
```

```powershell
docker compose -p ec0301-kafka exec -T mongo mongosh --quiet invernadero --eval 'db.telemetria_enriquecida.countDocuments()'
docker compose -p ec0301-kafka exec -T mongo mongosh --quiet invernadero --eval 'db.alertas_temperatura.countDocuments({temperatura:{$lte:30}})'
```

La segunda consulta debe devolver cero. Para detener solo los servicios de este proyecto sin borrar las colecciones: `docker compose -p ec0301-kafka stop`.

[Instrucciones de la actividad EC.03.01 — Kafka](https://javivetech.notion.site/Kafka-41d96afad3f680f9ba73fdc75c443722)
