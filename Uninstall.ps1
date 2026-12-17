$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\')
$expected=Join-Path $env:LOCALAPPDATA 'Programs\RAVIX Pro'
if ($root -ine $expected) { throw 'Uninstall only runs from the registered RAVIX Pro installation' }
Add-Type -AssemblyName System.Windows.Forms
if ([Windows.Forms.MessageBox]::Show('Remove RAVIX Pro application files? Your settings, history and generated media will remain in LocalAppData\RAVIX Pro. Old RAVIX is not affected.','Uninstall RAVIX Pro','YesNo') -ne 'Yes') { exit }
Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase) } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
$cep=Join-Path $env:APPDATA 'Adobe\CEP\extensions\RAVIXProStudio'
if (Test-Path -LiteralPath $cep) { $link=Get-Item -LiteralPath $cep; if($link.LinkType -eq 'Junction' -and [string]$link.Target -ieq (Join-Path $root 'connectors\studio')) { [IO.Directory]::Delete($cep) } }
foreach($shortcut in @((Join-Path ([Environment]::GetFolderPath('Programs')) 'RAVIX Pro.lnk'),(Join-Path ([Environment]::GetFolderPath('Desktop')) 'RAVIX Pro.lnk'))) { if(Test-Path -LiteralPath $shortcut){Remove-Item -LiteralPath $shortcut} }
Remove-Item -LiteralPath 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\RAVIXPro' -Recurse -ErrorAction SilentlyContinue
# Only remove the verified application directory; preserve separate data and agent settings.
Remove-Item -LiteralPath $root -Recurse -Force
