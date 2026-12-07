from pyspark.sql import functions as F
from spark_comun import consola, fuente

if __name__ == "__main__":
    spark, alertas = fuente("Kafka: temperatura media por ventana")
    try:
        medias = (alertas.withWatermark("evento", "30 seconds")
                  .groupBy(F.window("evento", "30 seconds", "10 seconds"), "sensor_id")
                  .agg(F.round(F.avg("temperatura"), 2).alias("temperatura_media"))
                  .select(F.col("window.start").alias("inicio_utc"),
                          F.col("window.end").alias("fin_utc"), "sensor_id", "temperatura_media"))
        consola(medias, "ventana", "update", "10 seconds")
    finally:
        spark.stop()
