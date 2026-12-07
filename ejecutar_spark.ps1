param(
    [Parameter(Mandatory=$true)][ValidateSet('conteo','ventana')][string]$Consulta,
    [switch]$Separado
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$settings = Join-Path $PSScriptRoot 'ivysettings.xml'
if (-not (Test-Path -LiteralPath $settings)) {
[IO.File]::WriteAllText($settings, @'
<ivysettings>
  <settings defaultResolver="central"/>
  <resolvers><ibiblio name="central" m2compatible="true" root="https://repo.maven.apache.org/maven2"/></resolvers>
</ivysettings>
'@)
}
$nombre = 'ec0301-spark-' + $Consulta
$params = @(
    '--rm','--name',$nombre,'--network','ec0301-kafka_default',
    '--mount',"type=bind,source=$PSScriptRoot,target=/practica,readonly",
    '--mount',"type=volume,source=ec0301-spark-ivy-$Consulta,target=/home/jovyan/.ivy2.5.2",
    '-e','KAFKA_BOOTSTRAP_SERVERS=kafka:29092',
    '-e','SPARK_CHECKPOINT_DIR=/tmp/ec0301',
    '--entrypoint','spark-submit','quay.io/jupyter/pyspark-notebook@sha256:7f6b154d9d1da3fc255492f3e051a9ccb02806449aa183726966ff5a56de9dfb',
    '--conf','spark.jars.ivySettings=/practica/ivysettings.xml',
    '--packages','org.apache.spark:spark-sql-kafka-0-10_2.13:4.3.0',
    "/practica/spark_$Consulta.py"
)
if ($Separado) { docker run -d @params } else { docker run @params }
if ($LASTEXITCODE) { throw "No se pudo ejecutar Spark $Consulta" }
