#!/usr/bin/env python3
import json, pathlib
p=pathlib.Path("data/audience_map.json")
d=json.loads(p.read_text())
d["steuer-nachzahlung-veranlagung"]=["solo","verheiratet","konkubinat","firma"]
p.write_text(json.dumps(d, indent=2, ensure_ascii=False)+"\n")
print("audience ok")
