from pathlib import Path
import subprocess
root = Path(__file__).resolve().parents[2]
subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'Rebuild.ps1')],check=True)
