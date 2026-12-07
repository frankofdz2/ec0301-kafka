import os
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType

def fuente(nombre):
    spark = (SparkSession.builder.appName(nombre).master("local[2]")
             .config("spark.sql.shuffle.partitions", "2")
             .config("spark.sql.session.timeZone", "UTC")
             .config("spark.ui.enabled", "false").getOrCreate())
    spark.sparkContext.setLogLevel("WARN")
    esquema = (StructType().add("sensor_id", "string")
               .add("temperatura", "double").add("timestamp", "string"))
    broker = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:19092")
    df = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", broker)
          .option("subscribe", "alertas-criticas").option("startingOffsets", "earliest")
          .load().select(F.from_json(F.col("value").cast("string"), esquema).alias("dato"))
          .select("dato.*").withColumn("evento", F.to_timestamp("timestamp"))
          .filter(F.col("evento").isNotNull() & F.col("sensor_id").isNotNull()))
    return spark, df

def consola(df, nombre, modo, intervalo):
    directorio = Path(os.getenv("SPARK_CHECKPOINT_DIR", "checkpoints")).resolve() / nombre
    consulta = (df.writeStream.format("console").outputMode(modo)
                .option("truncate", "false").option("numRows", "30")
                .option("checkpointLocation", directorio.as_uri())
                .trigger(processingTime=intervalo).start())
    try:
        consulta.awaitTermination()
    finally:
        consulta.stop()
