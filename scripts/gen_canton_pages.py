#!/usr/bin/env python3
"""Generate 26 canton hub pages x 4 languages from data/cantons_raw.json.
Path: /kanton/<slug>.html (+ en/ fr/ it/). Requires: python3 scripts/gen_canton_pages.py"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://steuerberatung.ch"
raw = json.load(open(os.path.join(ROOT, "data/cantons_raw.json"), encoding="utf-8"))
by_canton = {r["canton"]: r for r in raw}
EFF = json.load(open(os.path.join(ROOT, "data/cantons_effektiv.json"), encoding="utf-8"))
try:
    I18N = json.load(open(os.path.join(ROOT, "data/cantons_i18n.json"), encoding="utf-8"))
except Exception:
    I18N = {}
def fuss_kurz(s):
    import re as _re
    m = _re.match(r"\s*([0-9]+(?:[.,][0-9]+)?\s*%[^;)]*|[^;]*)", s or "")
    return (m.group(1).strip()[:28] if m else "–")

# slug + localized display names (official exonyms)
def _fr_canton(n):
    if n[0] in "AEIOUhàé": return "d\u2019" + n
    if n in ("Valais", "Jura"): return "du " + n
    if n == "Grisons": return "des " + n
    return "de " + n

CANTONS = [
 ("ZH","zuerich","Zürich","Zurich","Zurich","Zurigo"),
 ("BE","bern","Bern","Berne","Bern","Berna"),
 ("LU","luzern","Luzern","Lucerne","Lucerne","Lucerna"),
 ("UR","uri","Uri","Uri","Uri","Uri"),
 ("SZ","schwyz","Schwyz","Schwyz","Schwyz","Svitto"),
 ("OW","obwalden","Obwalden","Obwald","Obwald","Obvaldo"),
 ("NW","nidwalden","Nidwalden","Nidwald","Nidwald","Nidvaldo"),
 ("GL","glarus","Glarus","Glarus","Glaris","Glarona"),
 ("ZG","zug","Zug","Zug","Zoug","Zugo"),
 ("FR","freiburg","Freiburg","Fribourg","Fribourg","Friburgo"),
 ("SO","solothurn","Solothurn","Solothurn","Soleure","Soletta"),
 ("BS","basel-stadt","Basel-Stadt","Basel City","Bâle-Ville","Basilea Città"),
 ("BL","basel-landschaft","Basel-Landschaft","Basel Country","Bâle-Campagne","Basilea Campagna"),
 ("SH","schaffhausen","Schaffhausen","Schaffhausen","Schaffhouse","Sciaffusa"),
 ("AR","appenzell-ausserrhoden","Appenzell A.Rh.","Appenzell Outer Rhodes","Appenzell Rhodes-Extérieures","Appenzello Esterno"),
 ("AI","appenzell-innerrhoden","Appenzell I.Rh.","Appenzell Inner Rhodes","Appenzell Rhodes-Intérieures","Appenzello Interno"),
 ("SG","st-gallen","St. Gallen","St. Gallen","Saint-Gall","San Gallo"),
 ("GR","graubuenden","Graubünden","Grisons","Grisons","Grigioni"),
 ("AG","aargau","Aargau","Aargau","Argovie","Argovia"),
 ("TG","thurgau","Thurgau","Thurgau","Thurgovie","Turgovia"),
 ("TI","tessin","Tessin","Ticino","Tessin","Ticino"),
 ("VD","waadt","Waadt","Vaud","Vaud","Vaud"),
 ("VS","wallis","Wallis","Valais","Valais","Vallese"),
 ("NE","neuenburg","Neuenburg","Neuchâtel","Neuchâtel","Neuchâtel"),
 ("GE","genf","Genf","Geneva","Genève","Ginevra"),
 ("JU","jura","Jura","Jura","Jura","Giura"),
]

UI = {
"de": dict(foot='* Quelle der Steuerfüsse: <a href="{eu}" rel="noopener">ESTV – Steuersatz und Steuerfuss (PDF, Stand 1.1.2026)</a>. Effektive Belastung: Ehepaar ohne Kinder, steuerbares Einkommen CHF 85’000, mittlerer Gemeindesteuerfuss, berechnet mit dem eigenen Steuerrechner (Durchschnittswerte; Ihre Gemeinde weicht ab). Konkret rechnet der <a href="../rechner.html">Steuerrechner</a>.', src_estv_url="https://www.estv2.admin.ch/stp/ds/e-steuersatz-steuerfuss-de.pdf", src_tax="Kantonales Steueramt", src_etax="Offizielles Online-Tool", src_estv="ESTV: Steuersätze und Steuerfüsse", src_sthg="StHG (Bundesgesetz)", src_note="Amtliche Quellen; Stand der Steuerfüsse: ESTV-Erhebung per 1.1.2026.", ttl="Steuererklärung Kanton {n} {y}", ttl2="Steuererklärung {n} {y}",
 dsc="Steuererklärung {n} {y}: Frist, Steuerfuss, offizielles Online-Tool ({sw}) und kantonale Besonderheiten.",
 dsc2="Steuererklärung {n} {y}: Frist, Steuerfuss und offizielles Tool ({sw}).",
 h1="Kanton {n}", sub="Steuererklärung {y}: Fristen, Steuerfuss, offizielles Tool und Besonderheiten – kurz und amtlich belegt.",
 frist="Abgabefrist Steuerperiode {y}", fuss="Durchschnittlicher Steuerfuss (natürliche Personen)",
 tool="Online-Steuererklärung", amt="Kantonales Steueramt", spec="Besonderheiten",
 eff_h="Effektive Steuerbelastung", cmp_h="Steuerfüsse im Vergleich", cmp_intro="Der durchschnittliche Steuerfuss (Kanton + Gemeinden, Ehepaar ohne Kinder, ohne Kirchensteuer, Nettoabgabe) laut ESTV per 1.1.2026:",
 cmp_col1="Kanton", cmp_col2="Steuerfuss Hauptort", cmp_col3="Effektive Belastung*", back="Alle Kantone", cta="Steuererklärung im Kanton {n}Professionell machen lassen? Geprüfte Fachperson im Kanton {n} finden",
 more_h="Ratgeber-Artikel", ld_type="Steuererklärung {n}"),
"en": dict(foot='* Multiplier source: <a href="{eu}" rel="noopener">ESTV federal tax administration survey (PDF, as of 1.1.2026)</a>. Effective burden: married couple without children, taxable income CHF 85,000, average communal multiplier, computed with our own tax calculator (averages; your municipality may differ). Try our <a href="../rechner.html">tax calculator</a>.', src_estv_url="https://www.estv.admin.ch/en", src_tax="Cantonal tax administration", src_etax="Official online filing tool", src_estv="FTD: tax rates and multipliers", src_sthg="Tax Harmonisation Act (THA)", src_note="Official sources; multiplier data: FTD survey as of 1 Jan 2026.", ttl="Canton of {n} taxes {y}: deadline & e-filing", ttl2="Canton {n} {y}: taxes & e-filing", ttl3="{n} taxes {y}",
 dsc="Tax return {n} {y}: deadline, tax multiplier, official online tool ({sw}) and canton-specific facts.",
 dsc2="Tax return {n} {y}: deadline, multiplier and official tool ({sw}).",
 h1="Canton of {n}", sub="Tax return {y}: deadlines, tax multiplier, official tool and cantonal specifics – concise and sourced to official pages.",
 frist="Deadline tax period {y}", fuss="Average tax multiplier (natural persons)",
 tool="Online tax return", amt="Cantonal tax administration", spec="Cantonal specifics",
 eff_h="Effective tax burden", cmp_h="Tax multipliers compared", cmp_intro="Average tax multiplier (canton + communes, married couple without children, no church tax, net tax) per FTA as of 1 Jan 2026:",
 cmp_col1="Canton", cmp_col2="Multiplier (capital)", cmp_col3="Effective burden*", back="All cantons", cta="Have your {n} tax return done professionally? Find a vetted specialist in {n}",
 more_h="Related guides", ld_type="Tax return {n}"),
"fr": dict(foot='* Source des multiplicateurs : <a href="{eu}" rel="noopener">enquête AFC – taux et multiplicateurs (PDF, au 1.1.2026)</a>. Charge effective : couple marié sans enfants, revenu imposable CHF 85’000, multiplicateur communal moyen, calculé avec notre calculateur (moyennes ; votre commune peut varier). Concrètement : le <a href="../rechner.html">calculateur d’impôts</a>.', src_estv_url="https://www.estv2.admin.ch/stp/ds/e-steuersatz-steuerfuss-fr.pdf", src_tax="Administration fiscale cantonale", src_etax="Outil officiel de déclaration en ligne", src_estv="AFC : taux et multiplicateurs d’impôt", src_sthg="Loi sur l’harmonisation fiscale (LHID)", src_note="Sources officielles ; multiplicateurs : enquête de l’AFC au 1.1.2026.", ttl="Impôts canton {frn} {y} : délai et e-déclaration", ttl2="Impôts {frn} {y} : délai et e-déclaration", ttl3="Impôts {frn} {y}",
 dsc="Déclaration {n} {y}: délai, multiplicateur, outil officiel ({sw}) et particularités cantonales.",
 dsc2="Impôts {n} {y} : délai, multiplicateur et outil officiel ({sw}).",
 h1="Canton {frn}", sub="Déclaration d'impôts {y}: délais, multiplicateur, outil officiel et particularités cantonales – concis et sourcé aux pages officielles.",
 frist="Délai période fiscale {y}", fuss="Multiplicateur moyen (personnes physiques)",
 tool="Déclaration en ligne", amt="Administration fiscale cantonale", spec="Particularités cantonales",
 eff_h="Charge fiscale effective", cmp_h="Multiplicateurs comparés", cmp_intro="Multiplicateur moyen (canton + communes, couple marié sans enfants, sans impôt ecclésiastique, perception nette) selon l'AFC au 1er janvier 2026:",
 cmp_col1="Canton", cmp_col2="Multiplicateur (chef-lieu)", cmp_col3="Charge effective*", back="Tous les cantons", cta="Faire établir votre déclaration {n} par un spécialiste vérifié",
 more_h="Guides liés", ld_type="Déclaration d'impôts {n}"),
"it": dict(foot='* Fonte dei moltiplicatori: <a href="{eu}" rel="noopener">rilevazione AFC (PDF, al 1.1.2026)</a>. Carico effettivo: coppia sposata senza figli, reddito imponibile CHF 85’000, moltiplicatore comunale medio, calcolato con il nostro calcolatore (medie; il suo comune può variare). In concreto: il <a href="../rechner.html">calcolatore d’imposte</a>.', src_estv_url="https://www.estv.admin.ch/it", src_tax="Amministrazione fiscale cantonale", src_etax="Strumento ufficiale di dichiarazione online", src_estv="AFC : aliquote e moltiplicatori", src_sthg="Legge sull’armonizzazione fiscale (LAFI)", src_note="Fonti ufficiali ; moltiplicatori : rilevazione AFC al 1.1.2026.", ttl="Imposte cantone {n} {y}: termine e dichiarazione online", ttl2="Imposte {n} {y}: termine e dichiarazione online", ttl3="Imposte {n} {y}",
 dsc="Dichiarazione {n} {y}: termine, moltiplicatore, tool ufficiale ({sw}) e particolarità cantonali.",
 dsc2="Imposte {n} {y}: termine, moltiplicatore e tool ufficiale ({sw}).",
 h1="Cantone {n}", sub="Dichiarazione d'imposte {y}: termini, moltiplicatore, tool ufficiale e particolarità cantonali – conciso e con fonti ufficiali.",
 frist="Termine periodo fiscale {y}", fuss="Moltiplicatore medio (persone fisiche)",
 tool="Dichiarazione online", amt="Amministrazione cantonale delle imposte", spec="Particolarità cantonali",
 eff_h="Carico fiscale effettivo", cmp_h="Moltiplicatori a confronto", cmp_intro="Moltiplicatore medio (cantone + comuni, coppia sposata senza figli, senza imposta ecclesiastica, gettito netto) secondo l'AFC al 1.1.2026:",
 cmp_col1="Cantone", cmp_col2="Moltiplicatore (capoluogo)", cmp_col3="Carico effettivo*", back="Tutti i cantoni", cta="Far compilare la vostra dichiarazione {n} da uno specialista verificato",
 more_h="Guide correlate", ld_type="Dichiarazione d'imposte {n}"),
}

NAV = {
 "de": [("leistungen.html","Leistungen"),("werbung.html","Werbung"),("ratgeber.html","Ratgeber"),("rechner.html","Rechner"),("suche.html","Suche")],
 "en": [("leistungen.html","Services"),("werbung.html","Advertise"),("ratgeber.html","Guides"),("rechner.html","Calculator"),("search.html","Search")],
 "fr": [("leistungen.html","Prestations"),("werbung.html","Publicité"),("ratgeber.html","Guide fiscal"),("rechner.html","Calculateur"),("recherche.html","Recherche")],
 "it": [("leistungen.html","Prestazioni"),("werbung.html","Pubblicità"),("ratgeber.html","Guida fiscale"),("rechner.html","Calcolatore"),("ricerca.html","Ricerca")],
}
FOOT = {
 "de": dict(about="Ihr unabhängiger Partner für Steuern in der Schweiz. Steuer-Ratgeber, Rechner und Vermittlung geprüfter Fachpersonen – transparent und datenschutzkonform.", services=[("leistungen.html","Steuererklärung"),("leistungen.html","Steuerberatung"),("ratgeber.html","Ratgeber")], legal=[("impressum.html","Impressum"),("datenschutz.html","Datenschutz"),("agb.html","AGB")], contact=[("kontakt.html","Beratung anfragen")], hs="Services", hl="Rechtliches", hc="Kontakt", bottom="© 2026 steuerberatung.ch · Unabhängige Steuer-Information &amp; Vermittlung. steuerberatung.ch erbringt keine individuelle Steuer- oder Rechtsberatung. Die Beratung erfolgt ausschliesslich durch die vermittelten Fachpersonen."),
 "en": dict(about="Your independent partner for taxes in Switzerland. Tax guides, calculators and referral to vetted specialists – transparent and privacy-compliant.", services=[("leistungen.html","Tax return"),("leistungen.html","Tax advice"),("ratgeber.html","Guides")], legal=[("impressum.html","Imprint"),("datenschutz.html","Privacy"),("agb.html","Terms")], contact=[("kontakt.html","Request advice")], hs="Services", hl="Legal", hc="Contact", bottom="© 2026 steuerberatung.ch · Independent tax information &amp; partner mediation. steuerberatung.ch does not provide individual tax or legal advice. Advice is provided exclusively by the referred specialists."),
 "fr": dict(about="Votre partenaire indépendant pour les impôts en Suisse. Guides fiscaux, calculateurs et médiation de spécialistes vérifiés – en toute transparence et dans le respect de la protection des données.", services=[("leistungen.html","Déclaration d'impôts"),("leistungen.html","Conseil fiscal"),("ratgeber.html","Guides")], legal=[("impressum.html","Mentions légales"),("datenschutz.html","Protection des données"),("agb.html","CG")], contact=[("kontakt.html","Demander un conseil")], hs="Prestations", hl="Mentions", hc="Contact", bottom="© 2026 steuerberatung.ch · Information fiscale indépendante &amp; médiation. steuerberatung.ch ne fournit pas de conseil fiscal ou juridique individuel. Le conseil est fourni exclusivement par les spécialistes mandatés."),
 "it": dict(about="Il vostro partner indipendente per le imposte in Svizzera. Guide fiscali, calcolatori e mediazione di specialisti verificati – trasparente e conforme alla protezione dei dati.", services=[("leistungen.html","Dichiarazione d'imposte"),("leistungen.html","Consulenza fiscale"),("ratgeber.html","Guide")], legal=[("impressum.html","Colophon"),("datenschutz.html","Protezione dei dati"),("agb.html","CG")], contact=[("kontakt.html","Richiedere consulenza")], hs="Prestazioni", hl="Note legali", hc="Contatto", bottom="© 2026 steuerberatung.ch · Informazione fiscale indipendente &amp; mediazione. steuerberatung.ch non fornisce consulenza fiscale o giuridica individuale. La consulenza è fornita esclusivamente dagli specialisti incaricati."),
}
HL = {"de":"de-CH","en":"en","fr":"fr-CH","it":"it-CH"}
HTMLEN = {"de":"de","en":"en","fr":"fr-CH","it":"it-CH"}
MORE = {  # related articles per canton type: generic set (links exist in every lang dir)
 "de": [("steuer-checkliste-2026.html","Steuer-Checkliste 2026"),("steuererklaerung-fristen-2026-alle-kantone.html","Fristen Steuererklärung 2026: alle 26 Kantone"),("praemienverbilligung-2027-anmelden.html","Prämienverbilligung 2027 anmelden")],
 "en": [("steuer-checkliste-2026.html","Tax checklist 2026"),("steuererklaerung-fristen-2026-alle-kantone.html","Tax return 2026: filing deadlines, all 26 cantons"),("praemienverbilligung-2027-anmelden.html","Health insurance subsidy 2027")],
 "fr": [("steuer-checkliste-2026.html","Checklist déclaration 2026"),("steuererklaerung-fristen-2026-alle-kantone.html","Déclaration 2026 : échéances de dépôt, les 26 cantons"),("praemienverbilligung-2027-anmelden.html","Réduction de primes 2027")],
 "it": [("steuer-checkliste-2026.html","Checklist dichiarazione 2026"),("steuererklaerung-fristen-2026-alle-kantone.html","Dichiarazione 2026 : scadenze di deposito, i 26 cantoni"),("praemienverbilligung-2027-anmelden.html","Riduzione dei premi 2027")],
}
YEAR = "2026"

def esc(s): return s.replace("&","&amp;").replace("<","&lt;")

def _ttl(u, n):
    variant = None
    for key in ("ttl", "ttl2", "ttl3"):
        if key in u:
            variant = u[key].format(n=n, y=YEAR, frn=_fr_canton(n))
            if len(variant) + 20 <= 62:
                return variant
    return variant

def _dsc(u, n, y, sw):
    # length-aware meta description: fall back to the compact variant when the
    # long template busts the 158-char SERP limit (canton + e-tax tool names vary)
    for key in ("dsc", "dsc2"):
        if key in u:
            v = u[key].format(n=n, y=y, sw=sw)
            if len(v) <= 158:
                return v
    return u["dsc2"].format(n=n, y=y, sw=sw)

def page(lang, code, slug, names, idx):
    r = by_canton.get(code)
    if not r:
        print("NO DATA for", code); return 0
    r = dict(r)
    for ov in I18N.get(lang, []):
        if ov.get("canton") == code:
            for k, v in ov.items():
                if k != "canton": r[k] = v
            break
    n = names[idx - 1]
    u = UI[lang]
    assetup = "../" if lang == "de" else "../../"
    langup = "../"
    up = assetup
    dpath = f"kanton/{slug}.html" if lang == "de" else f"{lang}/kanton/{slug}.html"
    canon = SITE + ("/kanton/" if lang == "de" else f"/{lang}/kanton/") + slug + ".html"
    alts = "\n".join('<link rel="alternate" hreflang="%s" href="%s/%s%s">' % (HL[l], SITE, "" if l=="de" else l+"/", dpath.split(l+"/",1)[1] if l!="de" else dpath) for l in ["de"])
    alts = "\n".join('<link rel="alternate" hreflang="%s" href="%s/%skanton/%s.html">' % (HL[l], SITE, "" if l=="de" else l+"/", slug) for l in ["de","en","fr","it"]) + '\n<link rel="alternate" hreflang="x-default" href="%s/kanton/%s.html">' % (SITE, slug)
    nav = "\n".join('      <a href="%s%s">%s</a>' % (langup, p, t) for p, t in NAV[lang])
    sw = "\n".join('<a href="%s" class="lang%s"%s>%s</a>' % (
        (langup + "index.html") if l == lang else (assetup + ("index.html" if l == "de" else l + "/index.html")),
        " active" if l==lang else "", ' aria-current="true"' if l==lang else "", l.upper()) for l in ["de","en","fr","it"])
    f = FOOT[lang]
    fs = " ".join('<a href="%s%s">%s</a>' % (up, p, t) for p, t in f["services"])
    fl = " ".join('<a href="%s%s">%s</a>' % (up, p, t) for p, t in f["legal"])
    fc = " ".join('<a href="%s%s">%s</a>' % (up, p, t) for p, t in f["contact"])
    fuss = r.get("steuerfuss_2026") or "–"
    frist = r.get("abgabefrist_2026") or "–"
    sw_name = r.get("e_tax_software") or "–"
    sw_url = r.get("e_tax_url") or r.get("steueramt_url") or "#"
    amt_url = r.get("steueramt_url") or "#"
    bem = r.get("bemerkungen") or ""
    # comparison table (all 26, sorted by multiplier numeric)
    def num(x):
        try: return float(str(x).replace("%","").replace(",",".").strip())
        except Exception: return 999
    rows = sorted(CANTONS, key=lambda c: EFF.get(c[0], 999))
    cmp_rows = "".join(
        '<tr%s><td><a href="%s%s.html">%s</a></td><td>%s</td><td>%s</td></tr>' % (
        ' class="cmp-here"' if c[0]==code else "", "", c[1], c[idx + 1],
        fuss_kurz(by_canton.get(c[0],{}).get("steuerfuss_2026","–")), str(EFF.get(c[0],"–")) + " %") for c in rows)
    src_lbl = {"de":"Quellen","en":"Sources","fr":"Sources","it":"Fonti"}[lang]
    srcs = [(r.get("steueramt_url"), u["src_tax"]), (r.get("e_tax_url"), u["src_etax"]),
            (u["src_estv_url"], u["src_estv"]),
            ("https://www.fedlex.admin.ch/eli/cc/1990/54", u["src_sthg"])]
    src_html = "\n".join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (u_, l_) for u_, l_ in srcs if u_)
    srcbox = ('\n<section class="section sources"><div class="container"><h2>%s</h2><ul>%s</ul>\n'
              '<p class="src-note">%s</p></div></section>' % (src_lbl, src_html, u["src_note"]))

    more = "\n".join('<li><a href="%s%s">%s</a></li>' % (langup, s, t) for s, t in MORE[lang])
    cta_lbl = u["cta"].replace("{n}", n)
    dsc_txt = _dsc(u, n, YEAR, sw_name)
    ld = json.dumps([
      {"@context":SITE and "https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":{"de":"Start","en":"Home","fr":"Accueil","it":"Home"}[lang],"item":SITE+("/" if lang=="de" else "/%s/"%lang)},
        {"@type":"ListItem","position":2,"name":u["back"],"item":SITE+("/kanton/zuerich.html" if lang=="de" else "/%s/kanton/zuerich.html"%lang)},
        {"@type":"ListItem","position":3,"name":n,"item":canon}]},
      {"@context":"https://schema.org","@type":"WebPage","name":u["ld_type"].format(n=n),"description":dsc_txt,"url":canon,"inLanguage":HL[lang]}], ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="{HTMLEN[lang]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_ttl(u, n)} | steuerberatung.ch</title>
<meta name="description" content="{dsc_txt}">
<link rel="icon" type="image/png" sizes="32x32" href="{up}assets/favicon-32.png">
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:title" content="{u['ttl'].format(n=n,y=YEAR,frn=_fr_canton(n))}">
<meta property="og:description" content="{dsc_txt}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://steuerberatung.ch/assets/logo-512.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}assets/style.css">
<link rel="stylesheet" href="{up}assets/extra.css?v=11">
<link rel="stylesheet" href="{up}assets/redesign.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="site-header">
  <div class="container header-inner">
    <a class="logo" href="{langup}index.html"><img class="logo-img" src="{up}assets/logo.svg" alt="" width="32" height="32" aria-hidden="true"><span class="logo-text">steuerberatung<span class="accent">.ch</span></span></a>
    <button class="nav-toggle" type="button" aria-label="Menü" aria-expanded="false" aria-controls="main-nav">☰</button>
    <nav class="main-nav" id="main-nav">
{nav}
{sw}
    </nav>
  </div>
</header>
<main>
<div class="page-head">
  <div class="container">
    <h1>{u['h1'].format(n=n,frn=_fr_canton(n))}</h1>
    <p>{u['sub'].format(y=YEAR)}</p>
  </div>
</div>
<section class="section"><div class="container prose">
<div class="canton-facts">
  <div><h3>{u['frist']}</h3><p>{esc(frist)}</p></div>
  <div><h3>{u['fuss']}</h3><p>{esc(fuss_kurz(fuss))}</p></div>
  <div><h3>{u['eff_h']}</h3><p>{EFF.get(code, chr(8211))} %</p></div>
  <div><h3>{u['tool']}</h3><p><a href="{sw_url}" rel="noopener">{esc(sw_name)} →</a></p></div>
  <div><h3>{u['amt']}</h3><p><a href="{amt_url}" rel="noopener">{u['amt']} {n} →</a></p></div>
</div>
<h2>{u['spec']}</h2>
<p>{esc(bem)}</p>
<div class="cta-mid"><a href="{langup}kontakt.html">{cta_lbl} →</a></div>
<h2 id="cmp">{u['cmp_h']}</h2>
<p>{u['cmp_intro']}</p>
<table><thead><tr><th>{u['cmp_col1']}</th><th>{u['cmp_col2']}</th><th>{u['cmp_col3']}</th></tr></thead><tbody>{cmp_rows}</tbody></table>
<p><em>{u['foot'].format(eu=u['src_estv_url'])}</em></p>
<h2>{u['more_h']}</h2>
<ul>{more}</ul>
</div></section>
{srcbox}
</main>
<footer class="site-footer">
  <div class="container footer-grid">
    <div><img class="logo-img" src="{up}assets/logo.svg" alt="" width="28" height="28"><p>{f['about']}</p></div>
    <div><h3>{f['hs']}</h3><p>{fs}</p></div>
    <div><h3>{f['hl']}</h3><p>{fl}</p></div>
    <div><h3>{f['hc']}</h3><p>{fc}</p></div>
  </div>
  <div class="container footer-bottom"><p>{f['bottom']}</p></div>
</footer>
</body>
</html>
"""
    outdir = os.path.join(ROOT, "kanton" if lang == "de" else lang + "/kanton")
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, slug + ".html"), "w").write(html)
    return len(html)

count = 0
for lang, idx in [("de",1),("en",2),("fr",3),("it",4)]:
    for code, slug, *names in CANTONS:
        if page(lang, code, slug, names, idx): count += 1
print("canton pages written:", count)
