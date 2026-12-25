#!/usr/bin/env python3
import json, pathlib
p=pathlib.Path("scripts/related_map.json")
d=json.loads(p.read_text())
d["steuer-nachzahlung-veranlagung.html"]=["steuer-checkliste-2026.html","steuern-sparen-tipps.html","saeule-3a-nachzahlen.html"]
p.write_text(json.dumps(d, indent=2, ensure_ascii=False)+"\n")
print("ok")
