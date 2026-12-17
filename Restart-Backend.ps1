$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\')
try {$status=Invoke-RestMethod 'http://127.0.0.1:17941/status' -TimeoutSec 3} catch {$status=$null}
if($status){
 if($status.product -ne 'RAVIX Pro' -or [IO.Path]::GetFullPath($status.install_root).TrimEnd('\') -ine $root){throw 'Port is owned by a different installation'}
 $state=Invoke-RestMethod 'http://127.0.0.1:17941/api/status' -TimeoutSec 5
 if(@($state.jobs | Where-Object {$_.status -in @('queued','running','dispatched') -and $_.module -ne 'speech'}).Count){throw 'Finish or inspect active Flow/Studio jobs before restart'}
 $speech=Invoke-RestMethod 'http://127.0.0.1:17942/status' -TimeoutSec 5
 if(@($speech.jobs | Where-Object {$_.state -in @('queued','running','dispatched')}).Count){throw 'Finish Speech jobs before restart'}
 $process=Get-CimInstance Win32_Process -Filter "ProcessId=$($status.pid)"
 if($process.ExecutablePath -ine (Join-Path $root 'runtime\python.exe') -or $process.CommandLine -notlike '*app\hub.py*'){throw 'Backend process identity mismatch'}
 Stop-Process -Id $status.pid -ErrorAction Stop
}
& (Join-Path $root 'runtime\python.exe') (Join-Path $root 'app\service.py')
if($LASTEXITCODE -ne 0){throw 'Backend restart failed; check the separate data folder backend.log'}
Write-Output 'Pro backend restarted. Refresh the app window.'
