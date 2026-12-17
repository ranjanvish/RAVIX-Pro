import argparse,json,re,tomllib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--user-home',required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1];home=Path(a.user_home)
entry={'command':str(root/'runtime'/'python.exe'),'args':[str(root/'app'/'mcp.py')],'startup_timeout_sec':30,'tool_timeout_sec':360}
config=home/'.codex'/'config.toml';raw=config.read_text(encoding='utf-8-sig') if config.exists() else ''
parsed=tomllib.loads(raw);existing=parsed.get('mcp_servers',{}).get('ravix_pro')
if existing and any(existing.get(k)!=v for k,v in entry.items()):raise SystemExit('A different ravix_pro MCP configuration exists; inspect before replacing.')
if not existing:
 block='\n[mcp_servers.ravix_pro]\n'+''.join(k+' = '+json.dumps(v)+'\n' for k,v in entry.items())
 updated=raw.rstrip()+'\n'+block;tomllib.loads(updated)
 config.parent.mkdir(parents=True,exist_ok=True);config.write_text(updated,encoding='utf-8')
(root/'mcp-config.example.json').write_text(json.dumps({'mcpServers':{'ravix_pro':{'command':entry['command'],'args':entry['args']}}},indent=2))
print('Registered ravix_pro; all existing MCP servers preserved.')
