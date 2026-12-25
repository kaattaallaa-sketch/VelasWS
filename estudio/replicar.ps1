param(
    [string]$Compilador = 'clang++',
    [switch]$Zig
)
# Trabaja exclusivamente con la copia local de M1. No arranca MT5.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
function Invoke-VelasCompiler([string]$Source,[string]$Name) {
    $flags=@($Source,'-O3','-o',"lab/$Name.exe",'-fno-exceptions','-fno-rtti','-Wno-unused-command-line-argument')
    if($Zig){& $Compilador cc @flags}else{& $Compilador @flags}
    if($LASTEXITCODE -ne 0){throw "Error de compilación de $Name"}
}
function Invoke-VelasRun([string]$Name,[int]$Inicio,[int]$Fin,[int]$Coste,[int]$Spread,[string]$Salida) {
    & "lab/$Name.exe" USTEC $Inicio $Fin $Coste $Spread "lab/$Salida.csv"
    if($LASTEXITCODE -ne 0){throw "Error de simulación de $Name"}
}
Push-Location $root
try {
    if(!(Test-Path -LiteralPath 'lab/USTEC/2017.npy')){throw 'Faltan las barras locales. Consulte estudio/LEEME.md'}
    $env:ZIG_GLOBAL_CACHE_DIR="$root\lab\cachezig"
    python estudio/control.py
    if($LASTEXITCODE -ne 0){throw 'Error al generar controles'}
    Invoke-VelasCompiler estudio/pruebas.cpp pruebas
    & lab/pruebas.exe
    if($LASTEXITCODE -ne 0){throw 'Fallo en el núcleo de decisión'}
    Invoke-VelasCompiler estudio/replica.cpp replica
    Invoke-VelasRun replica 2019 2026 0 0 v110
    Invoke-VelasRun replica 2019 2026 50 50 v110cost
    Invoke-VelasRun replica 2017 2018 0 0 pre
    Invoke-VelasRun replica 2017 2018 50 50 precost
    foreach($name in 'control','sin_asia','sin_po3','sin_tarde'){
        Invoke-VelasCompiler "lab/$name.cpp" $name
        Invoke-VelasRun $name 2019 2026 0 0 "v110$name"
    }
    python estudio/contraste.py
    if($LASTEXITCODE -ne 0){throw 'No se pudo resumir el contraste'}
} finally {
    Pop-Location
}
