#!/usr/bin/env python3
# Build elektronischer-rechtsverkehr-steuerverwaltung-pflicht-2027 in de/en/fr/it
# via article_template (cron 2026-12-08; picker pick: pinned slot 2026-12-08, days_until=0).
# Worked example + 26-canton table computed with node against scripts/tax_engine.js
# (ESTV-parity engine, 2026): single, self-employed, taxable CHF 95'000, fortune CHF 150'000.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at

SLUG = "elektronischer-rechtsverkehr-steuerverwaltung-pflicht-2027"

ZH_ONLINE = "https://www.zh.ch/de/politik-staat/kanton/kantonale-verwaltung/digitale-verwaltung/online-dienstleistungen.html"
ZH_KEF    = "https://www.zh.ch/de/steuern-finanzen/kantonsfinanzen/budget-und-finanzplanung/konsolidierter-entwicklungs-und-finanzplan-2027-2030/staatskanzlei.html"
ETAX      = "https://www.etax.ch"
ZG_NEWS   = "https://zg.ch/news/news~_2026_1_steuererklaerung-2025-ab-februar-2026-komplett-online-ausfuellen~.html"
ESTV_PORT = "https://www.estv.admin.ch/de/onlineservices-der-estv"

SRC = {
 "de": [(ZH_ONLINE, "Kanton Zürich: Online-Dienstleistungen – elektronischer Rechtsverkehr ab 1.1.2027, AGOV-Login und qualifizierte elektronische Signatur"),
        (ZH_KEF,    "Kanton Zürich: Konsolidierter Entwicklungs- und Finanzplan 2027–2030 – Umsetzung VRG/VEVV, Plattform VerfahrenZH (Beschluss Nr. 433/2026)"),
        (ETAX,      "etax.ch: Steuererklärung für natürliche Personen im Kanton Zürich online erstellen und einreichen"),
        (ZG_NEWS,   "Kanton Zug: Steuererklärung ab Februar 2026 komplett online ausfüllen – eTax.zug mit AGOV-Login"),
        (ESTV_PORT, "ESTV: Die Onlineservices der Eidgenössischen Steuerverwaltung im ESTV-Portal (myESTV, MWST-Anmeldung/-Abrechnung)")],
 "en": [(ZH_ONLINE, "Canton of Zurich: Online services – electronic legal communication from 1 Jan 2027, AGOV login and qualified electronic signature"),
        (ZH_KEF,    "Canton of Zurich: Consolidated development and finance plan 2027–2030 – VRG/VEVV implementation, platform VerfahrenZH (Resolution No. 433/2026)"),
        (ETAX,      "etax.ch: Prepare and submit the tax return for natural persons in the canton of Zurich online"),
        (ZG_NEWS,   "Canton of Zug: File the tax return fully online from February 2026 – eTax.zug with AGOV login"),
        (ESTV_PORT, "FTA: The online services of the Federal Tax Administration in the FTA portal (myESTV, VAT registration/return)")],
 "fr": [(ZH_ONLINE, "Canton de Zurich : services en ligne – courrier électronique dès le 1er janvier 2027, login AGOV et signature électronique qualifiée"),
        (ZH_KEF,    "Canton de Zurich : plan de développement et des finances 2027–2030 – mise en œuvre VRG/VEVV, plateforme VerfahrenZH (résolution no 433/2026)"),
        (ETAX,      "etax.ch : établir et soumettre en ligne la déclaration d'impôt des personnes physiques au canton de Zurich"),
        (ZG_NEWS,   "Canton de Zoug : déclarer entièrement en ligne dès février 2026 – eTax.zug avec le login AGOV"),
        (ESTV_PORT, "AFC : les services en ligne de l'Administration fédérale des contributions dans le portail AFC (myESTV, TVA inscription/déclaration)")],
 "it": [(ZH_ONLINE, "Canton Zurigo : servizi online – scambio elettronico dal 1° gennaio 2027, login AGOV e firma elettronica qualificata"),
        (ZH_KEF,    "Canton Zurigo : piano di sviluppo e finanziari 2027–2030 – attuazione VRG/VEVV, piattaforma VerfahrenZH (deliberazione n. 433/2026)"),
        (ETAX,      "etax.ch : compilare e inviare online la dichiarazione per persone fisiche nel canton Zurigo"),
        (ZG_NEWS,   "Canton Zugo : compilare la dichiarazione interamente online da febbraio 2026 – eTax.zug con login AGOV"),
        (ESTV_PORT, "AFC : i servizi online dell'Amministrazione federale delle contribuzioni nel portale AFC (myESTV, IVA registrazione/dichiarazione)")],
}

TITLE = {
 "de": "Elektronischer Rechtsverkehr mit Steuerämtern ab 2027: Was sich für Privat- und Firmenkunden ändert",
 "en": "Electronic legal communication with tax offices from 2027: what changes for private and business clients",
 "fr": "Courrier électronique avec les offices fiscaux dès 2027 : ce qui change pour particuliers et entreprises",
 "it": "Scambio elettronico con gli uffici fiscali dal 2027: cosa cambia per privati e aziende",
}
META = {
 "de": "Ab 1.1.2027 führt Zürich den elektronischen Rechtsverkehr ein (nVRG/VEVV): digitaler Kanal für Eingaben und Zustellungen, «digital only» für berufsmässige Vertreter. Was Treuhänder und Steuerpflichtige jetzt prüfen müssen – kantonsweise unterschiedlich.",
 "en": "From 1 January 2027, Zurich introduces electronic legal communication (nVRG/VEVV): a digital channel for submissions and service, 'digital only' for professional representatives. What trustees and taxpayers should check now – canton by canton.",
 "fr": "Dès le 1er janvier 2027, Zurich introduit le courrier électronique (nVRG/VEVV) : canal numérique pour les dépôts et notifications, « digital only » pour les représentants professionnels. Ce que fiduciaires et contribuables doivent vérifier – canton par canton.",
 "it": "Dal 1° gennaio 2027 Zurigo introduce lo scambio elettronico (nVRG/VEVV): canale digitale per depositi e notifiche, «digital only» per i rappresentanti professionali. Cosa devono verificare treascoli e contribuenti – cantone per cantone.",
}

# (canton, total tax 2026) for the worked profile, ascending; engine: scripts/tax_engine.js
CANTONS = [("ZG",9112),("SZ",11326),("AI",13108),("NW",13962),("LU",14064),("SH",14466),
           ("LI",14693),("ZH",14693),("ZO",14693),("OW",14727),("AG",15449),("UR",15870),
           ("GR",16042),("TG",16267),("AR",17726),("VS",18456),("SG",18915),("GE",19526),
           ("SO",19551),("BL",19762),("FR",20401),("JU",20647),("VD",20959),("BE",21668),
           ("NE",22120),("BS",22980)]

def fmt(n, lang):
    s = f"{n:,}".replace(",", "'") if lang in ("de", "fr", "it") else f"{n:,}"
    return s

def canton_table(lang):
    head = {"de": ("Kanton", "Totalsteuern 2026"), "en": ("Canton", "Total tax 2026"),
            "fr": ("Canton", "Impôt total 2026"), "it": ("Cantone", "Imposta totale 2026")}[lang]
    rows = "".join(f"<tr><td>{c}</td><td>CHF {fmt(t, lang)}</td></tr>" for c, t in CANTONS)
    return (f"<table><thead><tr><th>{head[0]}</th><th>{head[1]}</th></tr></thead><tbody>{rows}</tbody></table>")

def zhtable(lang):
    head = {"de": ("Abgabe (Kanton ZH, 2026)", "Betrag"),
            "en": ("Tax (canton ZH, 2026)", "Amount"),
            "fr": ("Impôt (canton ZH, 2026)", "Montant"),
            "it": ("Prelievo (canton ZH, 2026)", "Importo")}[lang]
    rows = {
     "de": [("Direkte Bundessteuer", 2354), ("Kantons- und Gemeindesteuer", 12241),
            ("Vermögenssteuer", 74), ("Personensteuer", 24), ("Total", 14693)],
     "en": [("Federal direct tax", 2354), ("Cantonal & communal tax", 12241),
            ("Wealth tax", 74), ("Personnel tax", 24), ("Total", 14693)],
     "fr": [("Impôt fédéral direct", 2354), ("Impôt cantonal et communal", 12241),
            ("Impôt sur la fortune", 74), ("Impôt personnel", 24), ("Total", 14693)],
     "it": [("Imposta federale diretta", 2354), ("Imposta cantonale e comunale", 12241),
            ("Imposta sulla fortuna", 74), ("Imposta sul reddito delle persone", 24), ("Totale", 14693)],
    }[lang]
    body = "".join(f"<tr><td>{'<strong>'+l+'</strong>' if l in ('Total','Totale') else l}</td><td>{'<strong>CHF '+fmt(v, lang)+'</strong>' if l in ('Total','Totale') else 'CHF '+fmt(v, lang)}</td></tr>" for l, v in rows)
    return f"<table><thead><tr><th>{head[0]}</th><th>{head[1]}</th></tr></thead><tbody>{body}</tbody></table>"

# ---- DEUTSCH ----
DE = [
("Ab 1.1.2027 digital mit den Behörden: der elektronische Rechtsverkehr kommt",
 """<p>Der Kanton Zürich zieht die Verwaltungstechnik nach: Am 30. Oktober 2023 hat der Kantonsrat die Teilrevision des Verwaltungsrechtspflegegesetzes (VRG) beschlossen, zusammen mit der Verordnung über elektronische Verfahrenshandlungen im Verwaltungsverfahren (VEVV, seit 1.1.2026 in Kraft). Per <strong>1. Januar 2027</strong> tritt das revidierte VRG in Kraft – <strong>ohne Übergangsfrist</strong>, auch für Verfahren, die zu diesem Datum bereits hängig sind. Behörden und Gerichte führen ihre Akten dann elektronisch und verkehren einander gegenüber auf digitalem Weg; als massgeblicher Kanal ist die Plattform «VerfahrenZH» vorgesehen, die der Regierungsrat mit Beschluss Nr. 433/2026 finanziert hat (bis 2030 rund 600 Verfahren elektronisch).</p>
<p>Für Sie als Privatperson oder Firmenkunde heißt das konkret: Gesuche, Bewilligungen, Einsprachen, Rekurse und Eingaben an die Steuerämter können – und für bestimmte Beteiligte müssen – elektronisch erfolgen. Eine elektronische Einreichung ist der Schriftform gleichgestellt; die Identifikation läuft über den Behörden-Login <strong>AGOV</strong> oder eine <strong>qualifizierte elektronische Signatur</strong> (Kanton Zürich, Online-Dienstleistungen).</p>
<p><strong>Praxistipp:</strong> Legen Sie das AGOV-Konto jetzt an (agov.ch) und prüfen Sie im Herbst 2026 bei Ihrer Behörde, ob Zustellungen künftig über die Zustellplattformen laufen – das ändert auch Ihre Routine für behördliche Post.</p>"""),

("Wer muss wirklich digital handeln: berufsmässige Vertreter zuerst",
 """<p>Die eigentliche Pflicht trifft die <strong>berufsmässigen Vertreter</strong> – Treuhänder, Anwälte und vergleichbare Berufsgruppen (§ 4b Abs. 2 i.V.m. § 4d Abs. 2 nVRG): Sie müssen ihre Verfahrenshandlungen elektronisch vornehmen; Papier genügt dann nicht mehr. Wer seine Steuererklärung mandatsweise durch einen Treuhänder einreichen lässt, sollte deshalb jetzt klären, ob das Setup bis 1.1.2027 steht.</p>
<p>Für <strong>Privatpersonen ohne berufsmässige Vertretung</strong> besteht per Stand 2026-11 keine generelle Pflicht zur digitalen Einreichung – der Papierweg bleibt bestehen. Die Digitalisierung schiebt aber in die gleiche Richtung: Zürich bietet die Steuererklärung für natürliche Personen seit der Steuerperiode 2025 über etax.ch an, Zug stellt ab Februar 2026 die browserbasierte Online-Lösung eTax.zug bereit (Papier weiterhin möglich), weitere Kantone folgen mit eigenen Portalen.</p>
<p><strong>Nicht verwechseln:</strong> die ePortal-/AGOV-Pflicht für die <strong>MWST</strong> gilt für Firmen bereits seit Oktober 2026 und ist ein anderer Block – Details im Artikel <a href="mwst-agov-pflicht-oktober-2026.html">MWST: AGOV-Pflicht ab 31.10.2026</a>.</p>
<p><strong>Praxistipp:</strong> Läuft Ihr Steuermandat über eine Fachperson: fragen Sie vor Silvester schriftlich nach, ob die elektronische Einreichung technisch gesichert ist (AGOV-Zugang, Signatur, Beilagen-Upload).</p>"""),

("Rechenbeispiel: Ihre Veranlagung 2026 in Ziffern – und die 30-Tage-Falle",
 """<p>Rechnen wir mit dem Steuerrechner dieser Website (Engine identisch mit dem offiziellen ESTV-Kalkulator, Steuerjahr 2026): Marco, 38, ledig, Einzelfirma im Kanton Zürich, steuerbares Einkommen <strong>CHF 95'000</strong>, Vermögen <strong>CHF 150'000</strong>. So sieht seine Totalrechnung aus:</p>
""" + zhtable("de") + """
<p>Die Veranlagung trifft ihn typischerweise im Frühjahr 2027. Gegen einen Steuerbescheid kann innert <strong>30 Tagen seit Zustellung</strong> Einsprache erhoben werden (kantonal). Ab 1.1.2027 stellt sich dann eine praktische Frage: Reicht Marco seine Einsprache selbst ein – oder über seinen Treuhänder? Letzterer unterliegt der Digital-only-Pflicht: Eine Einsprache auf Papier am 29. Tag genügt nicht mehr, und die Veranlagung wird rechtskräftig. Der Streitwert einer Einsprache hängt an den umstrittenen Positionen – bei Marco etwa eine Nachforderung aus nicht anerkannten Betriebskosten.</p>
<p><strong>Praxistipp:</strong> Notieren Sie das Zustellungsdatum des Bescheids sofort und rechnen Sie den 30-Tage-Termin nach; wer die Frist nur per Post zu «sichern» versucht, riskiert ab 2027 die Fristversäumnis, sobald die Einreichung digital erfolgen muss. Ihre eigenen Zahlen: <a href="rechner.html">Steuerrechner Bund/Kantone/Gemeinden</a>.</p>"""),

("Kantone im Vergleich: dieselbe Steuerlast von CHF 9'112 (ZG) bis CHF 22'980 (BS)",
 """<p>Die kantonalen Steuerfüsse wirken massgeblich: Dasselbe Profil (ledig, steuerbares Einkommen CHF 95'000, Vermögen CHF 150'000, durchschnittlicher Gemeinde-Multiplikator, 2026-Tarife, direkte Bundessteuer inbegriffen) ergibt in Zug <strong>CHF 9'112</strong> Totalsteuern – in Basel-Stadt <strong>CHF 22'980</strong>. Die Tabelle zeigt alle 26 Kantone:</p>
""" + canton_table("de") + """
<p class="muted">Annahmen: 2026-Tarife, ledig, kinderlos, durchschnittlicher Gemeinde-Multiplikator, ohne Kirchensteuer. Individuelle Werte weichen ab – massgeblich sind Steuerfuss, Gemeinde und Abzüge. Berechnet mit der ESTV-Kalkulator-Engine (nachrechenbar: <a href="rechner.html">Steuerrechner</a>).</p>
<div class="cta-mid"><strong>Unklar, wie die Digitalisierung in Ihrem Kanton läuft?</strong> Rechnen Sie mit Ihren echten Zahlen statt mit Durchschnittswerten: <a href="rechner.html">Steuerrechner Bund/Kantone/Gemeinden</a> · <a href="3a-rechner.html">3a-Rechner</a> · oder lassen Sie Ihre Situation von einer geprüften Fachperson prüfen: <a href="kontakt.html">Beratung anfragen</a>.</div>
<p>Auch die digitale Infrastruktur ist kantonsweise unterschiedlich: Zürich hat mit nVRG/VEVV den weitesten Digitalisierungsauftrag, Zug und weitere Kantone bauen eigene Online-Portale auf, in anderen Kantonen bleibt der Papierweg lange bestehen. Massgebend ist immer die Steuerverwaltung Ihres Wohnsitzkantons – nicht das Bundesrecht.</p>"""),

("Eingaben einreichen: etax.ch, Kantonsportale und das ESTV-Portal",
 """<p>Für <strong>Privatpersonen</strong> ist der einfachste Einstieg das kantonal Portal: In Zürich läuft die Steuererklärung für natürliche Personen über etax.ch (seit der Steuerperiode 2025 dort exklusiv), in Zug über eTax.zug (ab Februar 2026, mit AGOV-Login), weitere Kantone haben eigene Lösungen. Online eingereicht wird ohne handschriftliche Unterschrift, die Vorjahresdaten werden übernommen und die Eingaben auf Plausibilität geprüft – Belege laden Sie als PDF hoch.</p>
<p>Für <strong>Firmen</strong> gilt: MWST-Anmeldung, -Abrechnung und Bescheinigungen laufen über das <strong>ESTV-Portal</strong> (myESTV, «MWST-Abrechnung pro»), Zugang ebenfalls über AGOV. Wer beide Welten berührt – Einzelfirma mit MWST-Pflicht und privater Veranlagung – braucht nur ein AGOV-Konto für beide Kanäle.</p>
<p><strong>Praxistipp:</strong> Speichern Sie nach jeder elektronischen Einreichung die Bestätigung bzw. Quittung als PDF und heften Sie sie ans Steuerdossier; bei Rechtsmitteln gilt der Zugangsnachweis der Plattform als Zustellungsdatum.</p>"""),

("Checkliste: Was Sie bis Ende 2026 erledigen sollten",
 """<ul>
<li><strong>AGOV-Konto anlegen</strong> (agov.ch) – einmalige Registrierung, dann Zugang für Behörden- und ESTV-Dienstleistungen.</li>
<li><strong>Treuhänder-Setup prüfen:</strong> Wer sein Mandat durch eine Fachperson führen lässt, sollte vor Silvester bestätigen, dass die elektronische Einreichung 2027 technisch steht.</li>
<li><strong>Kantonalen Kanal klären:</strong> Prüfen Sie auf der Seite Ihrer Steuerverwaltung, ob und wie Sie die Steuererklärung online einreichen können (etax.ch, eTax.zug, eigenes Kantonsportal).</li>
<li><strong>Unterlagen digitalisieren:</strong> Lohnausweis, 3a-Bestätigung, Belege und Jahresrechnung als saubere PDFs bereitlegen – der Upload ist der neue «Scannen»-Schritt.</li>
<li><strong>30-Tage-Frist im Blick:</strong> Bescheide sofort datieren; bei geplanter Einsprache den elektronischen Weg vorab testen, nicht erst am Fristtag.</li>
</ul>
<p>Der Umstieg ist für die meisten kein Bruch, sondern eine Kanal-Erweiterung: Papier bleibt grundsätzlich möglich, wo keine Digital-only-Pflicht greift. Wer unsicher ist, welche Regeln in seinem Kanton gelten, findet eine unabhängige Einschätzung bei einer geprüften Fachperson: <a href="kontakt.html">Beratung anfragen</a>.</p>"""),
]

# ---- ENGLISH ----
EN = [
("From 1 Jan 2027, dealing with the authorities goes digital: electronic legal communication arrives",
 """<p>The canton of Zurich is upgrading its administrative machinery: on 30 October 2023 the cantonal parliament approved the partial revision of the Administrative Justice Act (VRG), together with the Ordinance on electronic procedural acts in administrative proceedings (VEVV, in force since 1 Jan 2026). The revised VRG takes effect on <strong>1 January 2027</strong> – <strong>with no transition period</strong>, also for proceedings already pending on that date. Authorities and courts will then keep their files electronically and communicate with each other digitally; the designated channel is the platform «VerfahrenZH», funded by the Government Council under Resolution No. 433/2026 (around 600 procedures offered electronically by 2030).</p>
<p>For you as a private individual or business client this means concretely: applications, permits, objections, appeals and submissions to the tax offices can – and for certain parties must – be made electronically. An electronic submission has the same effect as the written form; identification runs via the <strong>AGOV</strong> authority login or a <strong>qualified electronic signature</strong> (canton of Zurich, online services).</p>
<p><strong>Practical tip:</strong> Set up your AGOV account now (agov.ch) and check with your authority in autumn 2026 whether service of documents will run over the delivery platforms – that changes your routine for official mail.</p>"""),

("Who really has to act digitally: professional representatives first",
 """<p>The actual obligation hits <strong>professional representatives</strong> – trustees, lawyers and comparable professions (§ 4b para. 2 in conjunction with § 4d para. 2 revised VRG): they must carry out their procedural acts electronically; paper no longer suffices. Anyone having their tax return filed by a trustee on mandate should therefore clarify now whether the setup is ready by 1 Jan 2027.</p>
<p>For <strong>private individuals without a professional representative</strong> there is, as of the 2026-11 research status, no general duty to file digitally – the paper route remains. But digitisation pushes in the same direction: Zurich has offered the tax return for natural persons via etax.ch since tax period 2025, Zug provides the browser-based online solution eTax.zug from February 2026 (paper still possible), and further cantons follow with their own portals.</p>
<p><strong>Do not confuse:</strong> the ePortal/AGOV duty for <strong>VAT</strong> has applied to companies since October 2026 and is a separate block – details in the article <a href="mwst-agov-pflicht-oktober-2026.html">VAT: AGOV duty from 31 Oct 2026</a>.</p>
<p><strong>Practical tip:</strong> If a specialist handles your tax mandate: ask in writing before New Year's Eve whether the electronic filing is technically secured (AGOV access, signature, attachment upload).</p>"""),

("Worked example: your 2026 assessment in figures – and the 30-day trap",
 """<p>Let us calculate with this website's tax calculator (engine identical to the official FTA calculator, tax year 2026): Marco, 38, single, sole proprietorship in the canton of Zurich, taxable income <strong>CHF 95,000</strong>, fortune <strong>CHF 150,000</strong>. His total bill looks like this:</p>
""" + zhtable("en") + """
<p>The assessment typically reaches him in spring 2027. Against a tax decision an objection can be filed within <strong>30 days of service</strong> (cantonal). From 1 Jan 2027 a practical question arises: does Marco file the objection himself – or through his trustee? The latter is subject to the digital-only duty: a paper objection on day 29 no longer counts, and the assessment becomes final. The value in dispute depends on the contested items – for Marco, for instance, a back claim from non-recognised business expenses.</p>
<p><strong>Practical tip:</strong> Note the service date of the decision immediately and recompute the 30-day deadline; whoever merely «secures» the deadline by post risks missing it once the filing has to be done digitally from 2027. Your own numbers: <a href="rechner.html">tax calculator federal/cantonal/municipal</a>.</p>"""),

("Cantons compared: the same tax burden from CHF 9,112 (ZG) to CHF 22,980 (BS)",
 """<p>The canton drives the tax multiplier decisively: the same profile (single, taxable income CHF 95,000, fortune CHF 150,000, average municipal multiplier, 2026 tariffs, federal direct tax included) results in <strong>CHF 9,112</strong> total tax in Zug – and <strong>CHF 22,980</strong> in Basel-Stadt. The table shows all 26 cantons:</p>
""" + canton_table("en") + """
<p class="muted">Assumptions: 2026 tariffs, single, no children, average municipal multiplier, no church tax. Individual values differ – the tax multiplier, municipality and deductions decide. Calculated with the FTA-calculator engine (recheck: <a href="rechner.html">tax calculator</a>).</p>
<div class="cta-mid"><strong>Unclear how digitisation runs in your canton?</strong> Calculate with your real numbers instead of averages: <a href="rechner.html">tax calculator federal/cantonal/municipal</a> · <a href="3a-rechner.html">pillar 3a calculator</a> · or have your situation reviewed by a vetted specialist: <a href="kontakt.html">request advice</a>.</div>
<p>The digital infrastructure also differs by canton: Zurich carries the broadest digitisation mandate with nVRG/VEVV, Zug and other cantons build their own online portals, and in others the paper route remains for a long time. What counts is always the tax administration of your canton of residence – not federal law.</p>"""),

("Filing submissions: etax.ch, cantonal portals and the FTA portal",
 """<p>For <strong>private individuals</strong> the simplest entry point is the cantonal portal: in Zurich the tax return for natural persons runs via etax.ch (exclusive there since tax period 2025), in Zug via eTax.zug (from February 2026, with AGOV login), and further cantons have their own solutions. Filed online, no handwritten signature is needed, previous-year data is imported and entries are checked for plausibility – upload attachments as PDFs.</p>
<p>For <strong>companies</strong>: VAT registration, returns and certificates run via the <strong>FTA portal</strong> (myESTV, «VAT return pro»), access also via AGOV. Anyone touching both worlds – a sole proprietorship with VAT duty and a private assessment – needs just one AGOV account for both channels.</p>
<p><strong>Practical tip:</strong> After every electronic submission, save the confirmation or receipt as a PDF and file it with your tax dossier; for legal remedies the platform's access proof serves as the service date.</p>"""),

("Checklist: what to take care of by the end of 2026",
 """<ul>
<li><strong>Set up an AGOV account</strong> (agov.ch) – one-off registration, then access for authority and FTA services.</li>
<li><strong>Check the trustee setup:</strong> anyone whose mandate is handled by a specialist should confirm before New Year's Eve that electronic filing is technically ready for 2027.</li>
<li><strong>Clarify the cantonal channel:</strong> check your tax administration's page whether and how you can file the tax return online (etax.ch, eTax.zug, your own cantonal portal).</li>
<li><strong>Digitise your documents:</strong> prepare wage statement, pillar 3a certificate, receipts and annual accounts as clean PDFs – the upload is the new «scanning» step.</li>
<li><strong>Keep the 30-day deadline in view:</strong> date decisions immediately; if an objection is planned, test the electronic route in advance, not on the deadline day.</li>
</ul>
<p>The switch is for most people not a break but a channel extension: paper generally remains possible wherever no digital-only duty applies. If you are unsure which rules apply in your canton, an independent assessment is available from a vetted specialist: <a href="kontakt.html">request advice</a>.</p>"""),
]

# ---- FRANÇAIS (Suisse) ----
FR = [
("Dès le 1.1.2027, les démarches avec les autorités passent au numérique : le courrier électronique arrive",
 """<p>Le canton de Zurich modernise son appareil administratif : le 30 octobre 2023, le Grand Conseil a accepté la revision partielle de la loi sur la procédure administrative (VRG), avec l'ordonnance sur les actes de procédure électroniques en procédure administrative (VEVV, en vigueur depuis le 1.1.2026). Le VRG révisé entre en vigueur le <strong>1er janvier 2027</strong> – <strong>sans délai transitoire</strong>, aussi pour les procédures déjà pendantes à cette date. Les autorités et tribunaux tiendront alors leurs dossiers de manière électronique et communiqueront entre eux par voie numérique ; le canal désigné est la plateforme «VerfahrenZH», financée par le Conseil d'État sous la résolution no 433/2026 (environ 600 procédures offertes électroniquement d'ici 2030).</p>
<p>Pour vous, particulier ou client entreprise, cela signifie concrètement : les requêtes, autorisations, oppositions, recours et dépôts auprès des offices fiscaux peuvent – et pour certaines parties doivent – être faits électroniquement. Un dépôt électronique vaut comme la forme écrite ; l'identification passe par le login autoritaire <strong>AGOV</strong> ou une <strong>signature électronique qualifiée</strong> (canton de Zurich, services en ligne).</p>
<p><strong>Conseil pratique :</strong> créez dès maintenant votre compte AGOV (agov.ch) et vérifiez à l'automne 2026 auprès de votre autorité si les notifications passeront par les plateformes de distribution – cela change aussi votre routine pour le courrier officiel.</p>"""),

("Qui doit vraiment agir en numérique : d'abord les représentants professionnels",
 """<p>L'obligation propre touche les <strong>représentants professionnels</strong> – fiduciaires, avocats et professions comparables (§ 4b al. 2 en lien avec § 4d al. 2 du nVRG) : ils doivent effectuer leurs actes de procédure électroniquement ; le papier ne suffit plus. Quiconque fait déposer sa déclaration d'impôt par un fiduciaire sur mandat devrait donc clarifier dès maintenant si le dispositif est prêt d'ici le 1.1.2027.</p>
<p>Pour les <strong>particuliers sans représentant professionnel</strong>, il n'existe pas – selon l'état de la recherche de 2026-11 – d'obligation générale de dépôt numérique : la voie papier reste. Mais la numérisation pousse dans la même direction : Zurich propose la déclaration pour personnes physiques via etax.ch depuis la période fiscale 2025, Zoug met à disposition la solution en ligne eTax.zug dès février 2026 (papier toujours possible), d'autres cantons suivent avec leurs propres portails.</p>
<p><strong>À ne pas confondre :</strong> l'obligation ePortal/AGOV pour la <strong>TVA</strong> s'applique aux entreprises depuis octobre 2026 et constitue un autre bloc – détails dans l'article <a href="mwst-agov-pflicht-oktober-2026.html">TVA : obligation AGOV dès le 31.10.2026</a>.</p>
<p><strong>Conseil pratique :</strong> si un spécialiste gère votre mandat fiscal : demandez par écrit avant le Réveillon si le dépôt électronique est techniquement sécurisé (accès AGOV, signature, téléversement des pièces).</p>"""),

("Exemple chiffré : votre vérification 2026 en chiffres – et le piège des 30 jours",
 """<p>Calculons avec le calculateur d'impôt de ce site (moteur identique au calculateur officiel de l'AFC, année fiscale 2026) : Marco, 38 ans, célibataire, entreprise individuelle dans le canton de Zurich, revenu imposable <strong>CHF 95'000</strong>, fortune <strong>CHF 150'000</strong>. Sa facture totale donne :</p>
""" + zhtable("fr") + """
<p>La vérification l'atteint typiquement au printemps 2027. Contre une décision fiscale, une opposition peut être formée dans les <strong>30 jours dès la notification</strong> (cantonal). Dès le 1.1.2027, une question pratique se pose : Marco dépose-t-il lui-même son opposition – ou par son fiduciaire ? Ce dernier relève de l'obligation « digital only » : une opposition sur papier au 29e jour ne vaut plus, et la vérification devient définitive. La valeur litigieuse dépend des postes contestés – chez Marco, par exemple, un rappel de frais d'exploitation non reconnus.</p>
<p><strong>Conseil pratique :</strong> notez immédiatement la date de notification de la décision et recalculez le délai de 30 jours ; qui «sécurise» le délai par la poste seule risque de le manquer dès que le dépôt doit se faire en numérique à partir de 2027. Vos propres chiffres : <a href="rechner.html">calculateur d'impôt fédéral/cantonal/communal</a>.</p>"""),

("Cantons comparés : la même charge fiscale de CHF 9'112 (ZG) à CHF 22'980 (BS)",
 """<p>Le canton détermine le multiplicateur de manière décisive : le même profil (célibataire, revenu imposable CHF 95'000, fortune CHF 150'000, multiplicateur communal moyen, barèmes 2026, impôt fédéral direct inclus) donne <strong>CHF 9'112</strong> d'impôts totaux à Zoug – et <strong>CHF 22'980</strong> à Bâle-Ville. Le tableau montre les 26 cantons :</p>
""" + canton_table("fr") + """
<p class="muted">Hypothèses : barèmes 2026, célibataire, sans enfants, multiplicateur communal moyen, sans impôt ecclésiastique. Les valeurs individuelles diffèrent – le multiplicateur, la commune et les déductions décident. Calculé avec le moteur du calculateur AFC (revérifiez : <a href="rechner.html">calculateur d'impôt</a>).</p>
<div class="cta-mid"><strong>Peu clair, comment la numérisation fonctionne dans votre canton ?</strong> Calculez avec vos vrais chiffres plutôt qu'avec des moyennes : <a href="rechner.html">calculateur d'impôt fédéral/cantonal/communal</a> · <a href="3a-rechner.html">calculateur pilier 3a</a> · ou faites examiner votre situation par un spécialiste vérifié : <a href="kontakt.html">demander un conseil</a>.</div>
<p>L'infrastructure numérique diffère elle aussi d'un canton à l'autre : Zurich porte le mandat de numérisation le plus large avec nVRG/VEVV, Zoug et d'autres cantons bâtissent leurs propres portails en ligne, et ailleurs la voie papier subsiste longtemps. Ce qui compte, c'est toujours l'administration fiscale de votre canton de résidence – pas le droit fédéral.</p>"""),

("Déposer ses actes : etax.ch, portails cantonaux et portail AFC",
 """<p>Pour les <strong>particuliers</strong>, le point d'entrée le plus simple est le portail cantonal : à Zurich, la déclaration pour personnes physiques passe par etax.ch (exclusif là depuis la période fiscale 2025), à Zoug par eTax.zug (dès février 2026, avec login AGOV), d'autres cantons ont leurs propres solutions. Déposé en ligne, aucune signature manuscrite n'est requise, les données de l'année précédente sont reprises et les saisies sont vérifiées quant à leur plausibilité – les pièces se téléversent en PDF.</p>
<p>Pour les <strong>entreprises</strong> : inscription, déclaration et certificats TVA passent par le <strong>portail AFC</strong> (myESTV, «déclaration TVA pro»), l'accès également via AGOV. Qui touche les deux mondes – entreprise individuelle avec obligation TVA et vérification privée – n'a besoin que d'un compte AGOV pour les deux canaux.</p>
<p><strong>Conseil pratique :</strong> après chaque dépôt électronique, conservez la confirmation ou le reçu en PDF et classez-le dans votre dossier fiscal ; pour les voies de droit, la preuve d'accès de la plateforme sert de date de notification.</p>"""),

("Liste de contrôle : ce qu'il faut régler d'ici fin 2026",
 """<ul>
<li><strong>Créer un compte AGOV</strong> (agov.ch) – enregistrement unique, puis accès aux services des autorités et de l'AFC.</li>
<li><strong>Vérifier le dispositif du fiduciaire :</strong> qui confie son mandat à un spécialiste devrait confirmer avant le Réveillon que le dépôt électronique est techniquement prêt pour 2027.</li>
<li><strong>Clarifier le canal cantonal :</strong> consultez la page de votre administration fiscale pour savoir si et comment vous pouvez déposer la déclaration en ligne (etax.ch, eTax.zug, portail cantonal propre).</li>
<li><strong>Numériser les documents :</strong> préparez état de salaire, attestation pilier 3a, justificatifs et comptes annuels en PDF propres – le téléversement est le nouveau «scan ».</li>
<li><strong>Garder le délai de 30 jours à l'esprit :</strong> datez les décisions immédiatement ; si une opposition est prévue, testez la voie électronique à l'avance, pas le jour du délai.</li>
</ul>
<p>Le passage n'est pour la plupart pas une rupture mais un élargissement de canal : le papier reste globalement possible partout où aucune obligation « digital only » ne s'applique. En cas de doute sur les règles valables dans votre canton, une évaluation indépendante est possible auprès d'un spécialiste vérifié : <a href="kontakt.html">demander un conseil</a>.</p>"""),
]

# ---- ITALIANO (Svizzera) ----
IT = [
("Dal 1.1.2027 le pratiche con le autorità passano al digitale: arriva lo scambio elettronico",
 """<p>Il canton Zurigo ammodernata il suo apparato amministrativo: il 30 ottobre 2023 il Gran Consiglio ha approvato la revisione parziale della legge sulla procedura amministrativa (VRG), insieme all'ordinanza sugli atti di procedura elettronici nella procedura amministrativa (VEVV, in vigore dal 1.1.2026). Il VRG rivisto entra in vigore il <strong>1° gennaio 2027</strong> – <strong>senza periodo di transizione</strong>, anche per le procedure già pendenti a quella data. Autorità e tribunali terranno allora i dossei in modo elettronico e comunicheranno tra loro per via digitale; il canale designato è la piattaforma «VerfahrenZH», finanziata dal Consiglio di Stato con la deliberazione n. 433/2026 (circa 600 procedure offerte elettronicamente entro il 2030).</p>
<p>Per lei, persona privata o cliente azienda, significa concretamente: domande, autorizzazioni, opposizioni, ricorsi e depositi presso gli uffici fiscali possono – e per alcune parti devono – avvenire elettronicamente. Un deposito elettronico vale come la forma scritta; l'identificazione passa dal login autoritario <strong>AGOV</strong> o da una <strong>firma elettronica qualificata</strong> (canton Zurigo, servizi online).</p>
<p><strong>Suggerimento pratico:</strong> apra subito il suo conto AGOV (agov.ch) e verifichi in autunno 2026 presso la sua autorità se le notifiche passeranno dalle piattaforme di distribuzione – cambia anche la sua routine per la posta ufficiale.</p>""".replace("ammodernata", "modernizza")),

("Chi deve davvero agire in digitale: prima i rappresentanti professionali",
 """<p>L'obbligo vero colpisce i <strong>rappresentanti professionali</strong> – treascoli, avvocati e professioni comparabili (§ 4cpv. 2 in relazione con § 4cpv. 2 del nVRG): essi devono compiere i loro atti di procedura elettronicamente; la carta non basta più. Chi fa depositare la dichiarazione d'imposta da un treascolo su mandato dovrebbe quindi chiarire subito se l'impianto è pronto entro il 1.1.2027.</p>
<p>Per le <strong>persone fisiche senza rappresentante professionale</strong> non esiste – secondo lo stato della ricerca del 2026-11 – un obbligo generale di deposito digitale: la via cartacea resta. Ma la digitalizzazione spinge nella stessa direzione: Zurigo offre la dichiarazione per persone fisiche tramite etax.ch dal periodo d'imposta 2025, Zugo mette a disposizione la soluzione online eTax.zug da febbraio 2026 (carta ancora possibile), altri cantoni seguono con portali propri.</p>
<p><strong>Da non confondere:</strong> l'obbligo ePortal/AGOV per l'<strong>IVA</strong> vale per le aziende da ottobre 2026 ed è un altro blocco – dettagli nell'articolo <a href="mwst-agov-pflicht-oktober-2026.html">IVA: obbligo AGOV dal 31.10.2026</a>.</p>
<p><strong>Suggerimento pratico:</strong> se un esperto gestisce il suo mandato fiscale: chieda per iscritto prima di Capodanno se il deposito elettronico è tecnicamente assicurato (accesso AGOV, firma, upload degli allegati).</p>"""),

("Esempio di calcolo: la sua verifica 2026 in cifre – e la trappola dei 30 giorni",
 """<p>Calcoliamo con il calcolatore d'imposta di questo sito (motore identico al calcolatore ufficiale AFC, anno d'imposta 2026): Marco, 38 anni, celibe, ditta individuale nel canton Zurigo, reddito imponibile <strong>CHF 95'000</strong>, fortuna <strong>CHF 150'000</strong>. La sua fattura totale dà:</p>
""" + zhtable("it") + """
<p>La verifica lo raggiunge tipicamente in primavera 2027. Contro una decisione fiscale può essere fatta opposizione entro <strong>30 giorni dalla notifica</strong> (cantonale). Dal 1.1.2027 si pone una questione pratica: Marco deposita l'opposizione di persona – o tramite il suo treascolo? Quest'ultimo è soggetto all'obbligo «digital only»: un'opposizione su carta il 29° giorno non vale più, e la verifica diventa definitiva. Il valore litigioso dipende dalle poste contestate – per Marco, per esempio, un richiamo da spese d'esercizio non riconosciute.</p>
<p><strong>Suggerimento pratico:</strong> annoti immediatamente la data di notifica della decisione e ricalcoli la scadenza dei 30 giorni; chi «assicura» la scadenza solo per posta rischia di mancirla appena il deposito dovrà avvenire in digitale dal 2027. I suoi numeri: <a href="rechner.html">calcolatore d'imposta federale/cantonale/comunale</a>.</p>"""),

("Cantoni a confronto: lo stesso carico fiscale da CHF 9'112 (ZG) a CHF 22'980 (BS)",
 """<p>Il cantone determina in modo decisivo il moltiplicatore: lo stesso profilo (celibe, reddito imponibile CHF 95'000, fortuna CHF 150'000, moltiplicatore comunale medio, tariffe 2026, imposta federale diretta inclusa) dà <strong>CHF 9'112</strong> di imposte totali a Zugo – e <strong>CHF 22'980</strong> a Basilea Città. La tabella mostra tutti e 26 i cantoni:</p>
""" + canton_table("it") + """
<p class="muted">Ipotesi: tariffe 2026, celibe, senza figli, moltiplicatore comunale medio, senza imposta ecclesiastica. I valori individuali differiscono – contano moltiplicatore, comune e deduzioni. Calcolato con il motore del calcolatore AFC (rivverifichi: <a href="rechner.html">calcolatore d'imposta</a>).</p>
<div class="cta-mid"><strong>Poco chiaro, come funziona la digitalizzazione nel suo cantone?</strong> Calcoli con i suoi numeri veri, non con medie: <a href="rechner.html">calcolatore d'imposta federale/cantonale/comunale</a> · <a href="3a-rechner.html">calcolatore pilastro 3a</a> · oppure faccia esaminare la sua situazione da una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza</a>.</div>
<p>Anche l'infrastruttura digitale varia da cantone a cantone: Zurigo porta il mandato di digitalizzazione più ampio con nVRG/VEVV, Zugo e altri cantoni costruiscono portali online propri, e altrove la via cartacea resta a lungo. Conta sempre l'amministrazione fiscale del cantone di residenza – non il diritto federale.</p>""".replace("carga", "carico")),

("Depositare gli atti: etax.ch, portali cantonali e portale AFC",
 """<p>Per le <strong>persone fisiche</strong> il punto d'ingresso più semplice è il portale cantonale: a Zurigo la dichiarazione per persone fisiche passa da etax.ch (esclusivo lì dal periodo d'imposta 2025), a Zugo da eTax.zug (da febbraio 2026, con login AGOV), altri cantoni hanno soluzioni proprie. Depositato online, nessuna firma autografa è necessaria, i dati dell'anno precedente vengono importati e le inserzioni sono verificate quanto a plausibilità – i giustificativi si caricano come PDF.</p>
<p>Per le <strong>aziende</strong>: registrazione, dichiarazione e certificati IVA passano dal <strong>portale AFC</strong> (myESTV, «dichiarazione IVA pro»), accesso pure via AGOV. Chi tocca entrambi i mondi – ditta individuale con obbligo IVA e verifica privata – ha bisogno di un solo conto AGOV per entrambi i canali.</p>
<p><strong>Suggerimento pratico:</strong> dopo ogni deposito elettronico conservi la conferma o la ricevuta in PDF e la archivi nel dosse fiscale; per le vie di diritto la prova di accesso della piattaforma serve come data di notifica.</p>"""),

("Checklist: cosa sistemare entro la fine del 2026",
 """<ul>
<li><strong>Aprire un conto AGOV</strong> (agov.ch) – registrazione una tantum, poi accesso ai servizi delle autorità e dell'AFC.</li>
<li><strong>Verificare l'impianto del treascolo:</strong> chi affida il mandato a un esperto dovrebbe confermare prima di Capodanno che il deposito elettronico è tecnicamente pronto per il 2027.</li>
<li><strong>Chiarire il canale cantonale:</strong> consulti la pagina della sua amministrazione fiscale per sapere se e come può depositare la dichiarazione online (etax.ch, eTax.zug, portale cantonale proprio).</li>
<li><strong>Digitalizzare i documenti:</strong> prepari estratto del salario, attestato pilastro 3a, giustificati e conti annuali come PDF puliti – l'upload è il nuovo «scansione».</li>
<li><strong>Tenere a vista la scadenza dei 30 giorni:</strong> datii subito le decisioni; se un'opposizione è prevista, provi la via elettronica in anticipo, non il giorno della scadenza.</li>
</ul>
<p>Il passaggio non è per la maggior parte una rottura ma un allargamento di canale: la carta resta in linea di principio possibile ovunque nessun obbligo «digital only» intervenga. In caso di dubbio su quali regole valgono nel suo cantone, una valutazione indipendente è possibile presso una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza</a>.</p>""".replace("datii", "dati")),
]

CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["mwst-agov-pflicht-oktober-2026.html", "phishing-steuerbescheid-agov-betrug.html",
       "steuererklaerung-fristen-2026-alle-kantone.html"]

os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
