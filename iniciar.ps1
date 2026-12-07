$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$compose = Join-Path $PSScriptRoot 'compose.yaml'
if (-not (Test-Path -LiteralPath $compose)) {
[IO.File]::WriteAllText($compose, @'
services:
  kafka:
    image: apache/kafka:3.8.1
    environment:
      KAFKA_NODE_ID: 1
      KAFKA_PROCESS_ROLES: broker,controller
      KAFKA_CONTROLLER_QUORUM_VOTERS: 1@kafka:29093
      KAFKA_LISTENERS: INTERNAL://:29092,CONTROLLER://:29093,EXTERNAL://:9092
      KAFKA_ADVERTISED_LISTENERS: INTERNAL://kafka:29092,EXTERNAL://localhost:19092
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: INTERNAL:PLAINTEXT,EXTERNAL:PLAINTEXT,CONTROLLER:PLAINTEXT
      KAFKA_INTER_BROKER_LISTENER_NAME: INTERNAL
      KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 1
      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 1
      KAFKA_AUTO_CREATE_TOPICS_ENABLE: "false"
      KAFKA_HEAP_OPTS: "-Xms256m -Xmx512m"
    ports: ["127.0.0.1:19092:9092"]
  mongo:
    image: mongo:7
    ports: ["127.0.0.1:27028:27017"]
    volumes: ["mongo_data:/data/db"]
volumes:
  mongo_data:
'@)
}
docker info --format '{{.ServerVersion}}'
if ($LASTEXITCODE) { throw 'Abre Docker Desktop en modo Linux y vuelve a intentar.' }
docker compose -p ec0301-kafka up -d
if ($LASTEXITCODE) { throw 'No se pudo iniciar Kafka y MongoDB.' }
$ready = $false
for ($i = 0; $i -lt 20; $i++) {
    docker compose -p ec0301-kafka exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --list 2>$null
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    Start-Sleep -Seconds 2
}
if (-not $ready) { throw 'Kafka no respondio en el tiempo esperado.' }
foreach ($t in 'telemetria-iot','telemetria-bruta','alertas-criticas') {
    docker compose -p ec0301-kafka exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic $t --partitions 1 --replication-factor 1
    if ($LASTEXITCODE) { throw "No se pudo crear el topic $t" }
}
docker compose -p ec0301-kafka ps
