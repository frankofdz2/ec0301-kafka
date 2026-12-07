param([int]$LecturasIot = 12, [int]$LecturasCrudas = 45)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $py)) { throw 'Primero prepara el entorno virtual indicado en README.md.' }
$salida = Join-Path $PSScriptRoot ('ejecucion\' + (Get-Date -Format yyyyMMdd-HHmmss-fff))
New-Item -ItemType Directory -Path $salida | Out-Null
$env:PYTHONUTF8 = '1'
$procesos = [System.Collections.Generic.List[System.Diagnostics.Process]]::new()
function Ejecutar([string]$nombre, [string[]]$argsPython) {
    $p = Start-Process -FilePath $py -ArgumentList (@('-u', "$nombre.py") + $argsPython) -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $salida "$nombre.log") -RedirectStandardError (Join-Path $salida "$nombre.err")
    $procesos.Add($p)
    return $p
}
Write-Host "Evidencias: $salida"
try {
    $iot = Ejecutar 'consumidor_iot'
    $filtro = Ejecutar 'filtro_alertas'
    $mongo = Ejecutar 'consumidor_mongodb'
    $p1 = Ejecutar 'productor_iot' @('--cantidad', $LecturasIot)
    $p2 = Ejecutar 'productor_sensor' @('--cantidad', $LecturasCrudas)
    while ((-not $p1.HasExited) -or (-not $p2.HasExited)) {
        foreach ($p in @($iot, $filtro, $mongo)) {
            $p.Refresh()
            if ($p.HasExited) { throw "Uno de los consumidores terminó antes de completar la prueba. Revisa los archivos .err en $salida" }
        }
        Start-Sleep -Seconds 2
        $p1.Refresh()
        $p2.Refresh()
    }
    if ($p1.ExitCode -ne 0 -or $p2.ExitCode -ne 0) { throw "Falló un productor. Revisa $salida" }
    Start-Sleep -Seconds 4
    & $py validar.py $salida
    if ($LASTEXITCODE) { throw 'La evidencia no pasa la validación; consulta los logs.' }
} finally {
    foreach ($p in $procesos) {
        $p.Refresh()
        if (-not $p.HasExited) { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
    }
}
