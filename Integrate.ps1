param([string]$UserHome=$env:USERPROFILE)
# Optional integration: run only after explicit approval for uninstall/MCP registration.
# This script does not change Adobe PlayerDebugMode or existing MCP server entries.
$ErrorActionPreference='Stop'
$target=Join-Path $UserHome 'AppData\Local\Programs\RAVIX Pro'
if (-not (Test-Path -LiteralPath (Join-Path $target 'app\hub.py'))) { throw 'Install Pro files first' }
$key='HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\RAVIXPro'
New-Item -Path $key -Force | Out-Null
$properties=@{DisplayName='RAVIX Pro';DisplayVersion='0.2.14';Publisher='RAVIX Pro';InstallLocation=$target;DisplayIcon=(Join-Path $target 'RAVIX Pro.exe');UninstallString=('powershell.exe -NoProfile -ExecutionPolicy Bypass -File "'+(Join-Path $target 'Uninstall.ps1')+'"')}
foreach($name in $properties.Keys){New-ItemProperty -Path $key -Name $name -Value $properties[$name] -PropertyType String -Force | Out-Null}
& (Join-Path $target 'runtime\python.exe') (Join-Path $target 'app\register_agent.py') --user-home $UserHome
if ($LASTEXITCODE -ne 0) { throw 'MCP configuration failed' }
Write-Output 'UNINSTALL_AND_MCP_REGISTERED'
