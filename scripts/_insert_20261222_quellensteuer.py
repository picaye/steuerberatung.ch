import io, json
SLUG="quellensteuer-nachtraegliche-veranlagung"
T={"ratgeber.html":"Quellensteuer oder ordentliche Veranlagung: Lohnt sich der Antrag?",
"en/ratgeber.html":"Source tax or regular assessment: is applying worthwhile?",
"fr/ratgeber.html":"Impôt à la source ou taxation ordinaire : vaut-il la peine de demander ?",
"it/ratgeber.html":"Imposta alla fonte o tassazione ordinaria: conviene presentare domanda?"}
for p,t in T.items():
    s=open(p,encoding="utf-8").read()
    assert SLUG not in s, p
    marker='    <ul class="tick">\n'
    assert marker in s, p
    s=s.replace(marker, marker+f'      <li><a href="{SLUG}.html">{t}</a></li>\n',1)
    open(p,"w",encoding="utf-8").write(s)
    print("inserted",p)
# audience_map
p="data/audience_map.json"; d=json.load(open(p,encoding="utf-8"))
d[SLUG]=["solo","verheiratet","konkubinat"]
json.dump(d, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("audience ok")
