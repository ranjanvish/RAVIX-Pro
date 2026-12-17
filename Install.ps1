param([string]$SourceRoot=$PSScriptRoot,[string]$UserHome=$env:USERPROFILE,[string]$NativeExe)
$ErrorActionPreference='Stop'
$SourceRoot=[IO.Path]::GetFullPath($SourceRoot)
if (!(Test-Path (Join-Path $SourceRoot 'runtime\python.exe'))) { throw 'Extract the complete Windows release ZIP first' }
$target=Join-Path $UserHome 'AppData\Local\Programs\RAVIX Pro'
$data=Join-Path $UserHome 'AppData\Local\RAVIX Pro'
$cep=Join-Path $UserHome 'AppData\Roaming\Adobe\CEP\extensions\RAVIXProStudio'
$shortcut=Join-Path $UserHome 'AppData\Roaming\Microsoft\Windows\Start Menu\Programs\RAVIX Pro.lnk'
if ((Split-Path $target -Leaf) -ne 'RAVIX Pro' -or -not $target.StartsWith((Join-Path $UserHome 'AppData\Local\Programs\'),[StringComparison]::OrdinalIgnoreCase)) { throw 'Invalid installation target' }
if (-not (Test-Path -LiteralPath (Join-Path $SourceRoot 'app\hub.py'))) { throw 'Incomplete source package' }
if ((Test-Path -LiteralPath $target) -and -not (Test-Path -LiteralPath (Join-Path $target 'release.json'))) { throw 'Target exists but is not a recognized RAVIX Pro installation' }
if (Test-Path -LiteralPath $cep) {
 $link=Get-Item -LiteralPath $cep -Force
 if ($link.LinkType -ne 'Junction' -or [string]$link.Target -ine (Join-Path $target 'connectors\studio')) { throw 'Pro CEP location is already used; inspect before replacing' }
}
# Stop only this Pro preview/install; never stop the old RAVIX application.
Get-CimInstance Win32_Process | Where-Object {
 ($_.Name -eq 'RAVIX Pro.exe' -and ($_.ExecutablePath -ieq (Join-Path $SourceRoot 'RAVIX Pro.exe') -or $_.ExecutablePath -ieq (Join-Path $target 'RAVIX Pro.exe'))) -or
 ($_.Name -in @('python.exe','pythonw.exe') -and ($_.ExecutablePath -ieq (Join-Path $SourceRoot 'runtime\python.exe') -or $_.ExecutablePath -ieq (Join-Path $target 'runtime\python.exe')) -and ($_.CommandLine -match '(hub.py|service.py|bridge[\\/]server.py)'))
} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop }
New-Item -ItemType Directory -Path $target,$data -Force | Out-Null
& robocopy.exe $SourceRoot $target /E /XJ /XD .git Important state tests __pycache__ 'RAVIX Pro.exe.WebView2' /XF '*.pyc' /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -gt 7) { throw "File installation failed: $LASTEXITCODE" }
if ($NativeExe) { Copy-Item -LiteralPath $NativeExe -Destination (Join-Path $target 'RAVIX Pro.exe') -Force }
# Preserve any preview receipts, without replacing existing installed data.
$previewState=Join-Path $SourceRoot 'state'
if (Test-Path -LiteralPath $previewState) {
 & robocopy.exe $previewState $data /E /XC /XN /XO /XJ /NFL /NDL /NJH /NJS /NP
 if ($LASTEXITCODE -gt 7) { throw 'Preview data migration failed' }
}
New-Item -ItemType Directory -Path (Split-Path $cep -Parent),(Split-Path $shortcut -Parent) -Force | Out-Null
if (-not (Test-Path -LiteralPath $cep)) { New-Item -ItemType Junction -Path $cep -Target (Join-Path $target 'connectors\studio') | Out-Null }
# No Adobe debug setting, registry registration or agent configuration is changed here.
$shell=New-Object -ComObject WScript.Shell
$lnk=$shell.CreateShortcut($shortcut);$lnk.TargetPath=Join-Path $target 'RAVIX Pro.exe';$lnk.WorkingDirectory=$target;$lnk.Save()
$desktop=Join-Path $UserHome 'Desktop\RAVIX Pro.lnk'
if (Test-Path -LiteralPath (Split-Path $desktop -Parent)) { $lnk=$shell.CreateShortcut($desktop);$lnk.TargetPath=Join-Path $target 'RAVIX Pro.exe';$lnk.WorkingDirectory=$target;$lnk.Save() }
Write-Output "INSTALLED|$target"
Write-Output "DATA|$data"
Write-Output "STUDIO|$cep"
Start-Process -FilePath (Join-Path $target 'RAVIX Pro.exe') -WorkingDirectory $target
