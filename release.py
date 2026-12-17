"""Stamp every Pro component from one release record before building."""
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
record = root / "release.json"
fields = {
 "connectors/flow/manifest.json": r'("version":\s*")[\d.]+',
 "connectors/speech/manifest.json": r'("version":\s*")[\d.]+',
 "connectors/speech/panel.html": r'(<span class="badge">v)[\d.]+',
 "connectors/studio/CSXS/manifest.xml": r'((?:ExtensionBundleVersion|Id="com.ravix.pro.studio" Version)=")[\d.]+',
 "app/hub.py": r"('(?:version|hubVersion)':')[\d.]+",
 "app/mcp.py": r"('serverInfo':\{'name':'RAVIX Pro','version':')[\d.]+",
 "app/service.py": r"(get\('hubVersion'\)==')[\d.]+",
 "Integrate.ps1": r"(DisplayVersion=')[\d.]+",
 "ui/index.html": r'(Installed build ·?\s*)[\d.]+',
 "app/Desktop.cs": r'(Assembly(?:File)?Version\(")[\d.]+',
 # "PROJECT_STATUS.json": r'("version":\s*")[\d.]+',
 # "INSTALL-VERIFICATION.json": r'("version":\s*")[\d.]+',
}
def sync():
 old = json.loads(record.read_text()) if record.exists() else {"version":"0.2.2"}
 digest = hashlib.sha256()
 files = list(root.glob("*.ps1")) + [Path(__file__).resolve()]
 for folder in ("app","ui","connectors","resources","assets","runtime"):
  files.extend(p for p in (root/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
 stamped = {}
 for key, pattern in fields.items():
  path = root/key
  value = path.read_text(encoding="utf-8-sig")
  normalized, count = re.subn(pattern,lambda m:m[1]+"{VERSION}",value)
  if not count: raise ValueError("Version field missing: "+key)
  stamped[path] = normalized
 for path in sorted(set(files)):
  digest.update(path.relative_to(root).as_posix().encode()+b"\0")
  data = stamped[path].encode() if path in stamped else path.read_bytes()
  digest.update(hashlib.sha256(data).digest())
 fingerprint = digest.hexdigest()
 version = old["version"]
 if fingerprint != old.get("fingerprint"):
  major,minor,patch=map(int,version.split("."))
  version=f"{major}.{minor}.{patch+1}"
 for path,template in stamped.items():
  value=template.replace("{VERSION}",version)
  if path.read_text(encoding="utf-8-sig")!=value:path.write_text(value,encoding="utf-8")
 record.write_text(json.dumps(dict(version=version,fingerprint=fingerprint),indent=2))
 print(version)
if __name__=="__main__":sync()
