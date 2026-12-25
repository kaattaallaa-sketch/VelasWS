param([Parameter(Mandatory=$true)][string]$DirectorioMT5)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$mt=(Resolve-Path -LiteralPath $DirectorioMT5).Path
$experts=Join-Path $mt 'MQL5\Experts'
$save=Join-Path $root 'lab\compilaciones'
if($mt.StartsWith($env:ProgramFiles) -or !(Test-Path -LiteralPath "$mt\Config\servers.dat")){throw 'Falta el terminal portátil de pruebas.'}
if(Get-Process -Name terminal64 -ErrorAction SilentlyContinue | Where-Object Path -EQ "$mt\terminal64.exe"){throw 'Cierra primero el terminal de pruebas.'}
$null=New-Item -ItemType Directory -Force -Path $save
python -B "$PSScriptRoot\variantes.py" "$experts"
if($LASTEXITCODE){throw 'No se generaron los controles.'}
foreach($n in 'Base','SinLocal','SinPO3','SinAsia','SinTarde','Apertura'){
    $src=Join-Path $experts "Prueba$n.mq5"
    $log=Join-Path $save "Prueba$n.log"
    if(Test-Path -LiteralPath $log){Remove-Item -LiteralPath $log}
    $before=(Get-Date).AddSeconds(-1)
    Start-Process -FilePath "$mt\metaeditor64.exe" -WorkingDirectory $mt -ArgumentList ('/portable /compile:"'+$src+'" /log:"'+$log+'"') -WindowStyle Hidden -Wait
    $ult=Get-Content -LiteralPath $log -Tail 1
    Write-Output "$n $ult"
    if($ult -notmatch '0 errors, 0 warnings' -or (Get-Item -LiteralPath "$experts\Prueba$n.ex5").LastWriteTime -lt $before){
        Get-Content -LiteralPath $log | Select-String 'error|warning'
        throw 'Falló la compilación'
    }
}
