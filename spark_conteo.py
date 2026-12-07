from spark_comun import consola, fuente

if __name__ == "__main__":
    spark, alertas = fuente("Kafka: conteo por sensor")
    try:
        conteo = alertas.groupBy("sensor_id").count().orderBy("sensor_id")
        consola(conteo, "conteo", "complete", "5 seconds")
    finally:
        spark.stop()
