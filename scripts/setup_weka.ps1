$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$wekaDirectory = Join-Path $projectRoot "tools\weka"
$wekaJar = Join-Path $wekaDirectory "weka.jar"
$bridgeSource = Join-Path $projectRoot "java_bridge\src\WekaPredictionService.java"
$bridgeBin = Join-Path $projectRoot "java_bridge\bin"
$wekaUrl = "https://repo1.maven.org/maven2/nz/ac/waikato/cms/weka/weka-stable/3.8.6/weka-stable-3.8.6.jar"

New-Item -ItemType Directory -Force -Path $wekaDirectory, $bridgeBin | Out-Null

if (-not (Test-Path -LiteralPath $wekaJar)) {
    Write-Host "Descargando Weka 3.8.6 desde Maven Central..."
    Invoke-WebRequest -Uri $wekaUrl -OutFile $wekaJar
}

$javacCommand = Get-Command javac -ErrorAction SilentlyContinue
if ($javacCommand) {
    $javacPath = $javacCommand.Source
} else {
    $localJavac = Get-ChildItem -LiteralPath (Join-Path $projectRoot "tools\runtime") -Filter "javac.exe" -File -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($localJavac) {
        $javacPath = $localJavac.FullName
    } else {
        throw "No se encontro javac. Instala JDK 17 y vuelve a ejecutar este script."
    }
}

Write-Host "Compilando el puente de prediccion Weka..."
& $javacPath -encoding UTF-8 -cp $wekaJar -d $bridgeBin $bridgeSource
if ($LASTEXITCODE -ne 0) {
    throw "La compilacion del puente Java fallo."
}

Write-Host "Integracion Weka preparada correctamente."
