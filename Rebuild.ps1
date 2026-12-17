param([switch]$Launch)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
& (Join-Path $root 'runtime\python.exe') (Join-Path $root 'release.py')
if($LASTEXITCODE){throw 'Release sync failed'}
$stage=Join-Path $root 'RAVIX Pro.new.exe'
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' /nologo /target:winexe "/win32icon:$root\assets\ravix-pro.ico" /reference:System.Windows.Forms.dll /reference:System.Drawing.dll "/reference:$root\Microsoft.Web.WebView2.Core.dll" "/reference:$root\Microsoft.Web.WebView2.WinForms.dll" "/out:$stage" "$root\app\Desktop.cs"
if($LASTEXITCODE -ne 0){throw 'Compilation failed; existing app unchanged'}
$exe=Join-Path $root 'RAVIX Pro.exe'
Get-Process -Name 'RAVIX Pro' -ErrorAction SilentlyContinue | Where-Object {$_.Path -ieq $exe} | ForEach-Object { $null=$_.CloseMainWindow(); if(-not $_.WaitForExit(5000)){throw 'Close the Pro window before replacing the executable'} }
Copy-Item -LiteralPath $stage -Destination $exe -Force
Remove-Item -LiteralPath $stage
if($Launch){Start-Process -FilePath $exe -WorkingDirectory $root}
Write-Output 'Native app rebuilt; no installer required. Running backend was preserved.'
