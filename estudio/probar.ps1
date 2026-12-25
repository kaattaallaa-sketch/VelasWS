param(
    [Parameter(Mandatory=$true)][string]$DirectorioMT5,
    [string]$Nombre='WS_Velas',
    [string]$Simbolo='USTEC',
    [string]$Inicio='2024.01.01',
    [string]$Fin='2026.01.01',
    [ValidateSet(0,1,4)][int]$Modelo=1,
    [string]$Etiqueta='verificacion',
    [string]$Ajustes='',
    [ValidateRange(1,100000000)][int]$Deposito=10000,
    [int]$Retraso=0,
    [int]$Segundos=2400,
    [switch]$SoloCompilar,
    [switch]$YaCompilado
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$mt=(Resolve-Path -LiteralPath $DirectorioMT5).Path
$experts=Join-Path $mt 'MQL5\Experts'
$tester=Join-Path $mt 'MQL5\Profiles\Tester'
$exe=Join-Path $mt 'terminal64.exe'
$save=Join-Path $root 'lab\informes'
if($Nombre -notmatch '^\w+$' -or $Etiqueta -notmatch '^[a-zA-Z0-9_-]+$' -or $Simbolo -notmatch '^\w+$'){throw 'Parámetro no válido'}
if($mt.StartsWith($env:ProgramFiles) -or !(Test-Path -LiteralPath "$mt\Config\servers.dat")){throw 'Se necesita una copia portátil configurada para hacer pruebas.'}
$null=New-Item -ItemType Directory -Force -Path $experts,$tester,$save
if(!$YaCompilado){
    foreach($n in 'WSCore.mqh',"$Nombre.mq5"){
        Copy-Item -LiteralPath "$root\$n" -Destination $experts -Force
    }
    $src=Join-Path $experts "$Nombre.mq5"
    $log=Join-Path $save "$Nombre-compilacion.log"
    if(Test-Path -LiteralPath $log){Remove-Item -LiteralPath $log}
    Start-Process -FilePath "$mt\metaeditor64.exe" -ArgumentList ('/portable /compile:"'+$src+'" /log:"'+$log+'"') -WindowStyle Hidden -Wait
    $ult=Get-Content -LiteralPath $log -Tail 1
    Write-Output $ult
    if($ult -notmatch '0 errors, 0 warnings' -or !(Test-Path -LiteralPath "$experts\$Nombre.ex5")){
        Get-Content -LiteralPath $log | Select-String 'error|warning'
        throw 'Falló la compilación'
    }
}
if($SoloCompilar){return}
if(Get-Process -Name terminal64 -ErrorAction SilentlyContinue | Where-Object Path -EQ $exe){throw 'La copia de pruebas ya está en ejecución.'}
if(!(Test-Path -LiteralPath "$experts\$Nombre.ex5")){throw 'Falta el ejecutable'}
$prms=''
if($Ajustes){
  Copy-Item -LiteralPath $Ajustes -Destination "$tester\$Etiqueta.set"
  $prms="ExpertParameters=$Etiqueta.set"
}
$ini=@"
[Common]
NewsEnable=0
KeepPrivate=0
[Experts]
Enabled=0
AllowLiveTrading=0
AllowDllImport=0
[Tester]
Expert=$Nombre.ex5
$prms
Symbol=$Simbolo
Period=M1
Model=$Modelo
ExecutionMode=$Retraso
Optimization=0
FromDate=$Inicio
ToDate=$Fin
ForwardMode=0
Deposit=$Deposito
Currency=USD
Leverage=1:30
UseLocal=1
UseRemote=0
UseCloud=0
Visual=0
Report=$Etiqueta
ReplaceReport=1
ShutdownTerminal=1
"@
$cfg=Join-Path $mt "$Etiqueta.ini"
$ini | Set-Content -LiteralPath $cfg -Encoding Unicode
$started=(Get-Date).AddSeconds(-1)
$p=Start-Process -FilePath $exe -WorkingDirectory $mt -ArgumentList ('/portable /config:"'+$cfg+'"') -WindowStyle Hidden -PassThru
Write-Output ("Prueba local $Etiqueta · PID "+$p.Id)
if(!$p.WaitForExit($Segundos*1000)){throw "Tiempo agotado, revisar el diario de la copia de prueba $mt"}
$rep=Get-Item -LiteralPath "$mt\$Etiqueta.htm" -ErrorAction SilentlyContinue
if(!$rep -or $rep.LastWriteTime -lt $started){throw "No se generó un informe nuevo. Revisar $mt\Tester\logs"}
Get-ChildItem -LiteralPath $mt -File | Where-Object {($_.Name -eq "$Etiqueta.htm" -or $_.Name -like "$Etiqueta*.png") -and $_.LastWriteTime -ge $started} | Copy-Item -Destination $save
Copy-Item -LiteralPath $cfg -Destination $save
Write-Output "$save\$Etiqueta.htm"
