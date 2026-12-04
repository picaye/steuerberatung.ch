#!/usr/bin/env python3
# Build saeule-3a-jahresende-einzahlung-2026 in de/en/fr/it via article_template
# (cron 2026-12-04; picker pick: pinned slot 2026-12-04, days_until=0).
# Worked example + 26-canton table computed with node against scripts/tax_engine.js
# (ESTV-parity engine, 2026): single, taxable CHF 73'000, contribution CHF 7'258.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at

SLUG = "saeule-3a-jahresende-einzahlung-2026"

BSV_PDF  = "https://www.bsv.admin.ch/dam/de/sd-web/sAgdISSXenMT/d_Betr%C3%A4ge%202026.pdf"
BSV_PAGE = "https://www.bsv.admin.ch/de/die-dritte-saeule"
ESTV_KS  = "https://www.estv.admin.ch/de/newnsb/uvIC0mFBWEozIsXH-rb49"
ESTV_27  = "https://www.estv.admin.ch/de/newnsb/6ck3kzVxBNQ4"
SG_STB   = "https://www.sg.ch/content/dam/sgch/steuern-finanzen/steuern/steuerbuch/art-29-52-stg/045_9.pdf"

SRC = {
 "de": [(BSV_PDF,  "BSV: Beträge gültig ab dem 1. Januar 2026 (PDF) – Säule 3a: 7’258 / 36’288 Fr."),
        (BSV_PAGE, "BSV: Die dritte Säule – gebundene Selbstvorsorge, Maximalbeträge, Berechtigung"),
        (ESTV_KS,  "ESTV: Aktualisiertes Kreisschreiben Nr. 18a zur steuerlichen Behandlung der Säule 3a (22.12.2025)"),
        (ESTV_27,  "ESTV/admin.ch: Höchstabzüge Säule 3a im Steuerjahr 2027 (05.10.2026)"),
        (SG_STB,   "SG Steuerbuch zu Art. 33 DBG: Säule 3a-Beiträge müssen bis 31.12. unwiderruflich und vermögenswirksam geleistet sein")]
,
 "en": [(BSV_PDF,  "FSO: Amounts valid from 1 January 2026 (PDF) – pillar 3a: CHF 7,258 / 36,288"),
        (BSV_PAGE, "FSO: The third pillar – tied recognised self-provision, maximum amounts, eligibility"),
        (ESTV_KS,  "ESTV: Updated Circular Letter No. 18a on the tax treatment of pillar 3a (22.12.2025)"),
        (ESTV_27,  "ESTV/admin.ch: Maximum pillar 3a deductions for the 2027 tax year (05.10.2026)"),
        (SG_STB,   "Cant. SG tax manual on Art. 33 DTA: pillar 3a contributions must be paid irrevocably and unconditionally by 31.12.")]
,
 "fr": [(BSV_PDF,  "OFAS: Montants valables dès le 1er janvier 2026 (PDF) – pilier 3a : 7’258 / 36’288 fr."),
        (BSV_PAGE, "OFAS: Le troisième pilier – prévoyance liée, montants maximaux, ayants droit"),
        (ESTV_KS,  "AFC: Circulaire no 18a actualisée sur le traitement fiscal du pilier 3a (22.12.2025)"),
        (ESTV_27,  "AFC/admin.ch: Déductions maximales du pilier 3a pour l’année fiscale 2027 (05.10.2026)"),
        (SG_STB,   "Mémentaire fiscal SG (art. 33 LIFD) : les cotisations 3a doivent être versées irrévocablement d’ici au 31.12.")]
,
 "it": [(BSV_PDF,  "UFS: Importi validi dal 1° gennaio 2026 (PDF) – pilastro 3a: 7’258 / 36’288 fr."),
        (BSV_PAGE, "UFS: Il terzo pilastro – previdenza vincolata, importi massimi, aventi diritto"),
        (ESTV_KS,  "AFC: Circolare n. 18a aggiornata sul trattamento fiscale del pilastro 3a (22.12.2025)"),
        (ESTV_27,  "AFC/admin.ch: Deduzioni massime del pilastro 3a per l’anno fiscale 2027 (05.10.2026)"),
        (SG_STB,   "Manuale fiscale SG (art. 33 DIF): i contributi 3a devono essere versati in modo irrevocabile entro il 31.12.")]
}

TITLE = {
 "de": "Säule 3a vor dem 31.12. einzahlen: Maximalbetrag 2026 und welcher Stichtag wirklich zählt",
 "en": "Pillar 3a before 31 December: 2026 maximum amounts – and the value date that really counts",
 "fr": "Pilier 3a avant le 31.12. : montants maximaux 2026 et le véritable délai de valeur",
 "it": "Pilastro 3a entro il 31.12.: importi massimi 2026 e la scadenza che conta davvero",
}
META = {
 "de": "CHF 7’258 mit Pensionskasse, bis CHF 36’288 ohne: die Maximalbeträge 2026 sind unverändert. Abziehbar ist aber nur, was Ihrem 3a-Konto bis am 31.12. unwiderruflich gutgeschrieben ist. Stichtag-Praxis, Rechenbeispiel und Kantone-Vergleich.",
 "en": "CHF 7,258 with a pension fund, up to CHF 36,288 without: the 2026 maximum amounts are unchanged. But you can only deduct what has irrevocably reached your pillar 3a account by 31 December. The value-date rule, a worked example and a canton-by-canton comparison.",
 "fr": "CHF 7’258 avec caisse de pension, jusqu’à CHF 36’288 sans : les montants maximaux 2026 sont inchangés. Mais seule est déductible la cotisation parvenue irrévocablement sur le compte 3a avant le 31.12. Délai de valeur, exemple chiffré et comparaison intercantonale.",
 "it": "CHF 7’258 con cassa pensione, fino a CHF 36’288 senza: gli importi massimi 2026 restano invariati. Ma è deducibile soltanto ciò che è giunto irrevocabilmente sul conto 3a entro il 31.12. La scadenza che vale, un esempio di calcolo e il confronto tra i cantoni.",
}

CANTONS = [("NE","2’041","28,1","2,041","28.1","2’041","28,1","2’041","28,1"),
           ("BL","2’037","28,1","2,037","28.1","2’037","28,1","2’037","28,1"),
           ("FR","2’001","27,6","2,001","27.6","2’001","27,6","2’001","27,6"),
           ("JU","1’972","27,2","1,972","27.2","1’972","27,2","1’972","27,2"),
           ("GE","1’906","26,3","1,906","26.3","1’906","26,3","1’906","26,3"),
           ("TI","1’879","25,9","1,879","25.9","1’879","25,9","1’879","25,9"),
           ("BE","1’865","25,7","1,865","25.7","1’865","25,7","1’865","25,7"),
           ("VD","1’865","25,7","1,865","25.7","1’865","25,7","1’865","25,7"),
           ("SO","1’862","25,7","1,862","25.7","1’862","25,7","1’862","25,7"),
           ("SG","1’849","25,5","1,849","25.5","1’849","25,5","1’849","25,5"),
           ("VS","1’819","25,1","1,819","25.1","1’819","25,1","1’819","25,1"),
           ("BS","1’749","24,1","1,749","24.1","1’749","24,1","1’749","24,1"),
           ("AR","1’621","22,3","1,621","22.3","1’621","22,3","1’621","22,3"),
           ("GR","1’601","22,1","1,601","22.1","1’601","22,1","1’601","22,1"),
           ("GL","1’538","21,2","1,538","21.2","1’538","21,2","1’538","21,2"),
           ("AG","1’524","21,0","1,524","21.0","1’524","21,0","1’524","21,0"),
           ("TG","1’500","20,7","1,500","20.7","1’500","20,7","1’500","20,7"),
           ("ZH","1’466","20,2","1,466","20.2","1’466","20,2","1’466","20,2"),
           ("SH","1’433","19,7","1,433","19.7","1’433","19,7","1’433","19,7"),
           ("NW","1’304","18,0","1,304","18.0","1’304","18,0","1’304","18,0"),
           ("LU","1’275","17,6","1,275","17.6","1’275","17,6","1’275","17,6"),
           ("UR","1’222","16,8","1,222","16.8","1’222","16,8","1’222","16,8"),
           ("AI","1’160","16,0","1,160","16.0","1’160","16,0","1’160","16,0"),
           ("OW","1’152","15,9","1,152","15.9","1’152","15,9","1’152","15,9"),
           ("SZ","1’029","14,2","1,029","14.2","1’029","14,2","1’029","14,2"),
           ("ZG","834","11,5","834","11.5","834","11,5","834","11,5")]

def canton_table(li):
    # li=0 DE,1 EN,2 FR,3 IT ; amounts at index 2+li*2, pct at 3+li*2
    rows = "".join(f"<tr><td>{c}</td><td>CHF {amt}</td><td>{p}%</td></tr>"
                   for c, a_de, p_de, a_en, p_en, a_fr, p_fr, a_it, p_it in CANTONS
                   for amt, p in [(a_de,p_de),(a_en,p_en),(a_fr,p_fr),(a_it,p_it)][li:li+1])
    return rows

# ---- DEUTSCH ----
DE = [
("Maximalbetrag 2026: CHF 7’258 mit Pensionskasse – 20 % bis CHF 36’288 ohne",
 """<p>Für das Steuerjahr 2026 gelten dieselben Höchstbeträge wie 2025, wie das BSV in seiner amtlichen Übersicht «Beträge gültig ab dem 1. Januar 2026» festhält: Angestellte mit Anschluss an eine Vorsorgeeinrichtung der 2. Säule dürfen <strong>CHF 7’258</strong> einzahlen. Erwerbstätige ohne Pensionskasse – typischerweise viele Selbständigerwerbende – haben Anspruch auf den «grossen» Beitrag: <strong>20 Prozent des Nettoerwerbseinkommens, maximal CHF 36’288</strong> (Art. 7 BVV 3; BSV). Massgebend ist die tatsächliche Zugehörigkeit, nicht der Vertragsname: Wer als GmbH-Geschäftsführer einer Pensionskasse angeschlossen ist, bleibt beim kleinen Betrag.</p>
<p>Die Beträge hängen am oberen BVG-Grenzbetrag (8 % bzw. 40 % davon) und werden nicht jährlich bewegt. Bereits beschlossen ist die nächste Erhöhung: Ab dem <strong>1. Januar 2027</strong> gilt neu <strong>CHF 7’373</strong> mit Pensionskasse bzw. maximal <strong>CHF 36’864</strong> ohne (Medienmitteilung von ESTV/admin.ch vom 5. Oktober 2026). Für Ihre Steuererklärung 2026 ändert das nichts – und für die Planung 2027 nur eines: Wer 2026 und 2027 je den Maximalbetrag einbezahlt, nutzt 2026 CHF 7’258 <em>und</em> 2027 CHF 7’373 – der alte Einwand «nächstes Jahr ist der Betrag höher, also warten» geht steuerlich nicht auf, weil jede Einzahlung nur im Jahr ihrer Gutschrift abziehbar ist.</p>
<p><strong>Praxistipp:</strong> Prüfen Sie im Dezember-Auszug oder auf Ihrer 3a-Plattform den verfügbaren Restbetrag, bevor Sie überweisen – Teilzahlungen aus dem laufenden Jahr werden dort bereits vom Maximum abgezogen, und der nachträgliche Einkauf folgt eigenen Regeln (siehe unten).</p>"""),

("Welcher Stichtag zählt: die unwiderrufliche Gutschrift – nicht der Überweisungsauftrag",
 """<p>Entscheidend ist der Zugang, nicht der Absendebutton: Die Beiträge müssen <strong>im Steuerjahr geleistet</strong> sein. Die kantonalen Steuerbücher präzisieren es einhellig – anerkannt wird der Abzug, wenn die Einzahlung <strong>bis spätestens 31. Dezember für das betreffende Jahr unwiderruflich und vermögenswirksam</strong> erfolgt ist (SG Steuerbuch zu Art. 33 DBG; gleichsinnig das basellandschaftliche Steuerbuch 29 Nr. 14). Ist Ihr Kontokorrent am 31.12. belastet, Ihrem 3a-Konto das Geld aber erst am 4. Januar gutgeschrieben, fällt der Abzug ins Steuerjahr 2027 – und für 2026 unwiderruflich aus. Auch nach Jahresabschluss lässt sich «nichts mehr nachbessern».</p>
<p>Der Kalender 2026 hilft und täuscht zugleich: Der <strong>31. Dezember 2026 ist ein Donnerstag</strong>, der Freitag darauf (Neujahr) ist Feiertag – der letzte ordentliche Bankarbeitstag des Jahres ist also tatsächlich der Donnerstag selbst. Elektronische Inlandzahlungen werden innert der Annahmefrist der Bank normalerweise gleichentags wertgestellt; Banken und Vorsorgestiftungen kennen aber teils frühere interne Annahmeschlusszeiten am letzten Tag. Wer einen <strong>Dauerauftrag</strong> auf den 31.12. laufen hat, sollte ihn auf einen früheren Tag umstellen: Am Jahresende hängt die Ausführung an der internen Verarbeitungsreihenfolge der Bank, und Verzögerungen rutschen über den Neujahrsfeiertag.</p>
<p><strong>Praxistipp:</strong> Lösen Sie die Einzahlung nicht am Stichtag selbst aus, sondern bis spätestens <strong>Montag, 28. Dezember</strong> (besser: Anfang Dezember) und kontrollieren Sie im Auszug der 3a-Stiftung, dass die <strong>Wertstellung per 31.12.2026 oder früher</strong> erfolgt ist. Eine schriftliche Einzahlungsbestätigung der Bank genügt der Steuerbehörde erfahrungsgemäss als Nachweis.</p>"""),

("Rechenbeispiel: Was die volle Einzahlung tatsächlich zurückbringt",
 """<p>Rechnen wir mit dem Steuerrechner dieser Website (Engine identisch mit dem offiziellen ESTV-Kalkulator, Steuerjahr 2026): Anna, 34, ledig, wohnt und arbeitet im Kanton Zürich und ist einer Pensionskasse angeschlossen. Ihr steuerbares Einkommen 2026 beträgt <strong>CHF 73’000</strong> (nach Sozialabzügen und Berufskostenpauschale), ihr Vermögen ausserhalb der Säule 3a ist bescheiden. Sie zahlt den vollen Maximalbetrag von CHF 7’258 ein und senkt ihr steuerbares Einkommen auf CHF 65’742.</p>
<table><thead><tr><th>Abgabe (Kanton ZH, 2026)</th><th>Ohne 3a-Einzahlung</th><th>Mit CHF 7’258</th></tr></thead><tbody>
<tr><td>Direkte Bundessteuer</td><td>CHF 1’058</td><td>CHF 841</td></tr>
<tr><td>Kantons- und Gemeindesteuer (Ø Multiplikator)</td><td>CHF 8’076</td><td>CHF 6’827</td></tr>
<tr><td><strong>Total</strong></td><td><strong>CHF 9’158</strong></td><td><strong>CHF 7’692</strong></td></tr>
</tbody></table>
<p>Anna spart <strong>CHF 1’466</strong> – rund 20,2 % der Einzahlung, aufgeteilt in CHF 217 Bundessteuer und CHF 1’249 Kantons- und Gemeindesteuer. Zusätzlich kommt der «zweite Beleg»: Das 3a-Guthaben ist von der <strong>Vermögenssteuer befreit</strong>, Zinserträge sind steuerfrei. Der Bezug selbst wird später separat und reduziert besteuert – deshalb lohnt die Einzahlung umso mehr, je höher der heutige Grenzsteuersatz ist (Details zum Staffelungs-Taktieren: <a href="saeule-3a-bezug-staffeln.html">Säule 3a Bezug: gestaffelt auszahlen</a>).</p>
<p><strong>Praxistipp:</strong> Ihre Zahlen sind anders? Der <a href="3a-rechner.html">3a-Rechner</a> zeigt Ersparnis und Maximalbetrag für Ihr persönliches Einkommen – inkl. Bundes-, Kantons- und Gemeindesteuer.</p>"""),

("Kantone im Vergleich: dieselbe Einzahlung – Ersparnis zwischen CHF 834 (ZG) und CHF 2’041 (NE)",
 """<p>Weil Kantons- und Gemeindesätze stark auseinanderliegen, variiert die Ersparnis auf exakt derselben Einzahlung um mehr als das Doppelte. Die Tabelle zeigt die Steuerwirkung von CHF 7’258 für Anna (ledig, steuerbares Einkommen CHF 73’000, je nach Kanton mit dessen Landesdurchschnitts-Multiplikator der Gemeinden; direkte Bundessteuer inbegriffen):</p>
<table><thead><tr><th>Kanton</th><th>Ersparnis Total</th><th>in % der Einzahlung</th></tr></thead><tbody>""" + canton_table(0) + """</tbody></table>
<p class="muted">Annahmen: 2026-Tarife, ledig, kinderlos, steuerbares Einkommen CHF 73’000, durchschnittlicher Gemeinde-Multiplikator, ohne Kirchensteuer. Individuelle Werte weichen ab – massgeblich sind Grenzsteuersatz und Gemeinde. Quelle der Berechnung: ESTV-Kalkulator-Engine (hier nachrechenbar: <a href="rechner.html">Steuerrechner</a>).</p>
<div class="cta-mid"><strong>Lohnt sich Ihre Einzahlung – ganz konkret?</strong> Rechnen Sie mit Ihren echten Zahlen statt mit Durchschnittswerten: <a href="3a-rechner.html">zum 3a-Rechner</a> · <a href="rechner.html">Steuerrechner Bund/Kantone/Gemeinden</a> · oder lassen Sie Ihre Jahresend-Strategie von einer geprüften Fachperson prüfen: <a href="kontakt.html">Beratung anfragen</a>.</div>
<p>Die Spanne hat eine praktische Konsequenz: In hoch progressierten Kantonen (Neuenburg, Basel-Landschaft, Freiburg, Genf) holt eine Rückzahlung des Dispo-Kredits aus 3a-Mitteln fast einen Viertel der Einzahlung zurück; in Zug oder Schwyz sind es gut ein Zehntel. Heiratet jemand oder wechselt die Niederlassung, verschiebt sich die Rechnung komplett – der 3a-Entscheid ist deshalb Teil der Jahresplanung, nicht bloss eine Dezember-Pflichtübung.</p>
<p><strong>Praxistipp:</strong> Wer umzieht oder vor einem Heiratsdatum steht, rechnet beide Szenarien – verheiratet verdoppelt sich der Anspruch je Paar (siehe Abschnitt unten), das ändert auch die Progression.</p>"""),

("Sonderfälle: Austrittsjahr, Ehepaare und verpasste Jahre",
 """<p><strong>Pensionierung 2026 oder 2027:</strong> Im Jahr, in dem die Erwerbstätigkeit endet, darf letztmals der volle Jahresbeitrag einbezahlt werden – die Zahlung muss aber <em>zwingend während der Dauer der Erwerbstätigkeit</em> erfolgen (Art. 7 Abs. 4 BVV 3; SG Steuerbuch). Nach dem letzten Arbeitstag nehmen Banken und Versicherungen keine Beiträge mehr entgegen. Wer per Ende Januar 2027 pensioniert wird und noch 2026er Luft hat, zahlt also besser <em>vor</em> dem Austritt – und prüft, ob der 2026er Beitrag bereits gänzlich geleistet ist.</p>
<p><strong>Ehepaare und eingetragene Partnerschaften:</strong> Der Anspruch ist strikt individuell. Beide benötigen ein eigenes AHV-pflichtiges Erwerbseinkommen und je ein eigenes 3a-Konto; dann stehen 2026 <strong>zwei Mal CHF 7’258</strong> (total CHF 14’516) zur Verfügung. Eine Person ohne eigenes Erwerbseinkommen hat keinen eigenen Abzugsanspruch (BSV; Kreisschreiben ESTV Nr. 18a) – das Einkommen des Partners macht daraus keinen gemeinsamen Topf.</p>
<p><strong>Verpasste Jahre ab 2025:</strong> Neu können Beitragslücken der Jahre ab 2025 nachträglich geschlossen werden – bis zu zehn Jahre rückwirkend, erstmals im Steuerjahr 2026, geknüpft an strenge Voraussetzungen (u. a. muss der laufende Maximalbetrag voll einbezahlt sein; BSV, Kreisschreiben Nr. 18a). Wichtig: Der nachträgliche Einkauf ist ein <em>zweites, eigenes Regime</em> neben der ordentlichen 2026er Einzahlung – Details und Beispielrechnung im Artikel <a href="saeule-3a-nachzahlen.html">Säule 3a nachzahlen: Lücke ab 2026</a>.</p>
<p><strong>Praxistipp:</strong> Prüfen Sie als Paar beide Konten getrennt – häufig ist der Maximalbetrag des einen schon erfüllt und beim anderen klärt bis Mitte Dezember noch Luft. Das Geld dafür ist meist da; der Stichtag gilt pro Person.</p>"""),

("Checkliste: So landet Ihre 3a-Einzahlung sicher in der Steuer 2026",
 """<ul>
<li><strong>Betrag klären:</strong> CHF 7’258 mit Pensionskassenanschluss; ohne Anschluss 20 % des Erwerbseinkommens, max. CHF 36’288 (Obergrenze erreicht ab CHF 181’440 Einkommen).</li>
<li><strong>Frist respektieren:</strong> Massgebend ist die unwiderrufliche Gutschrift auf dem 3a-Konto per <strong>31.12.2026</strong> (Donnerstag) – Überweisung wenige Tage zuvor auslösen, nicht am Stichtag.</li>
<li><strong>Gutschrift prüfen:</strong> Dezember-Auszug der Vorsorgestiftung kontrollieren (Datum/Wertstellung) und Bestätigung für die Steuererklärung aufbewahren.</li>
<li><strong>Sonderfälle checken:</strong> Austrittsjahr (Einzahlung vor Erwerbsende!), zweites Einkonto der Partnerin/des Partners, allfälliger Nachhol-Einkauf 2025.</li>
<li><strong>Wirkung sehen:</strong> Ersparnis mit dem <a href="3a-rechner.html">3a-Rechner</a> kalkulieren – sie reicht kantonal von rund CHF 834 bis CHF 2’041 auf den vollen 2026er Maximalbetrag.</li>
</ul>
<p>Wer die Frist für 2026 verpasst, kann den ordentlichen Betrag <strong>nicht</strong> im nächsten Januar «dazulegen» – er fällt fürs Steuerjahr 2026 ersatzlos aus. Bei grösseren Beträgen, einem laufenden Austritt oder einem geplanten Umzug lohnt sich eine vorgängige Prüfung durch eine geprüfte Fachperson: <a href="kontakt.html">unverbindliche Beratung anfragen</a>.</p>"""),
]

# ---- ENGLISH ----
EN = [
("The 2026 maximum: CHF 7,258 with a pension fund – 20% up to CHF 36,288 without",
 """<p>For the 2026 tax year the ceiling amounts remain identical to 2025, as the FSO confirms in its official overview «Amounts valid from 1 January 2026»: employees affiliated with an occupational pension scheme (pillar 2) may pay in <strong>CHF 7,258</strong>. Earners without a pension fund – typically many self-employed persons – are entitled to the «large» contribution: <strong>20 per cent of net employment income, capped at CHF 36,288</strong> (Art. 7 OPV 3; FSO). What counts is the actual affiliation, not the job title: an LLC managing director or an exempted executive who is enrolled in a pension fund stays on the small amount.</p>
<p>The amounts track the upper BVG limit (8% and 40% of it) and do not move every year. The next increase has already been decided: from <strong>1 January 2027</strong> the ceilings rise to <strong>CHF 7,373</strong> with a pension fund and <strong>CHF 36,864</strong> without (ESTV/admin.ch media release of 5 October 2026). That changes nothing for your 2026 tax return – and for planning it means only this: whoever pays into pillar 3a in both 2026 and 2027 uses CHF 7,258 <em>and</em> CHF 7,373 in their respective years. The old argument «next year the amount is higher, so wait» fails, because every contribution is deductible only in the year in which it is credited.</p>
<p><strong>Practical tip:</strong> Check the remaining available amount on your 3a account before you transfer – ordinary payments made during the year are already netted off the maximum, and the retroactive buy-in follows its own rules (see below).</p>"""),

("Which deadline really counts: the irrevocable credit – not the payment instruction",
 """<p>What matters is arrival, not the send button: contributions must be <strong>paid within the tax year</strong>. The cantonal tax manuals state this uniformly – the deduction is recognised only if the payment has reached the pension account <strong>irrevocably and with effect on assets by 31 December of the relevant year at the latest</strong> (St. Gallen tax manual on Art. 33 DTA; the Basel-Landschaft Steuerbuch 29 No. 14 reads the same). If your current account is debited on 31 December but the 3a account only receives the money on 4 January, the deduction falls in tax year 2027 – and is lost for 2026 for good. Nothing can be «improved retroactively» after year-end.</p>
<p>The 2026 calendar helps and misleads at once: <strong>31 December 2026 is a Thursday</strong> and the following Friday (New Year) is a public holiday – so Thursday is genuinely the last regular banking day of the year. Domestic electronic transfers instructed within the bank's acceptance window are normally valued the same day, but banks and pension foundations often operate earlier internal cut-offs on year-end day. Anyone with a <strong>standing order</strong> on 31 December should shift it to an earlier date: at year end the value date depends on the bank's internal processing sequence, and any slip moves the credit past New Year.</p>
<p><strong>Practical tip:</strong> Do not trigger the payment on the deadline day itself – instruct it by <strong>Monday, 28 December</strong> at the latest (better: early December) and check the 3a foundation's statement that the <strong>value date is 31.12.2026 or earlier</strong>. A written payment confirmation from the bank typically satisfies the tax office as evidence.</p>"""),

("Worked example: what the full contribution actually returns",
 """<p>Let us compute with this site's tax engine (identical to the official ESTV calculator, tax year 2026): Anna, 34, single, lives and works in the canton of Zurich and is affiliated with a pension fund. Her 2026 taxable income is <strong>CHF 73,000</strong> (after social contributions and the professional-expense deduction); assets outside pillar 3a are modest. She pays in the full maximum of CHF 7,258, cutting taxable income to CHF 65,742.</p>
<table><thead><tr><th>Levy (canton ZH, 2026)</th><th>Without 3a payment</th><th>With CHF 7,258</th></tr></thead><tbody>
<tr><td>Federal income tax</td><td>CHF 1,058</td><td>CHF 841</td></tr>
<tr><td>Cantonal &amp; communal tax (avg. multiplier)</td><td>CHF 8,076</td><td>CHF 6,827</td></tr>
<tr><td><strong>Total</strong></td><td><strong>CHF 9,158</strong></td><td><strong>CHF 7,692</strong></td></tr>
</tbody></table>
<p>Anna saves <strong>CHF 1,466</strong> – about 20.2% of the contribution, split into CHF 217 federal tax and CHF 1,249 cantonal/communal tax. There is a second benefit as well: the 3a assets are <strong>exempt from wealth tax</strong> and the interest income is untaxed. Withdrawals are taxed later at a reduced rate – which is why the contribution pays off the more, the higher your current marginal rate (staggered withdrawals: <a href="saeule-3a-bezug-staffeln.html">Pillar 3a withdrawal: spread over years</a>).</p>
<p><strong>Practical tip:</strong> Your figures differ? The <a href="3a-rechner.html">3a calculator</a> shows the saving and your personal maximum – including federal, cantonal and communal tax.</p>"""),

("Canton comparison: same contribution – savings from CHF 834 (ZG) to CHF 2,041 (NE)",
 """<p>Because cantonal and communal rates diverge sharply, the return on exactly the same payment varies by more than a factor of two. The table shows the tax effect of CHF 7,258 for Anna (single, taxable income CHF 73,000, each canton at its average communal multiplier; direct federal tax included):</p>
<table><thead><tr><th>Canton</th><th>Total saving</th><th>% of the payment</th></tr></thead><tbody>""" + canton_table(1) + """</tbody></table>
<p class="muted">Assumptions: 2026 tariffs, single, no children, taxable income CHF 73,000, average communal multiplier, church tax excluded. Individual values differ – marginal rate and municipality are decisive. Computed with the ESTV-calculator engine (verify yourself: <a href="rechner.html">tax calculator</a>).</p>
<div class="cta-mid"><strong>Is your payment worth it – concretely?</strong> Run your real figures instead of averages: <a href="3a-rechner.html">open the 3a calculator</a> · <a href="rechner.html">federal/cantonal/communal tax calculator</a> · or have your year-end strategy checked by a verified professional: <a href="kontakt.html">request advice</a>.</div>
<p>The spread has a practical consequence: in highly progressive cantons (Neuchâtel, Basel-Landschaft, Fribourg, Geneva) the saving comes close to a quarter of the contribution; in Zug or Schwyz it is just over a tenth. A marriage or a change of residence resets the arithmetic completely – which makes the 3a decision part of the annual plan, not a December routine.</p>
<p><strong>Practical tip:</strong> If you are moving or facing a wedding date, compute both scenarios – married couples double the entitlement per couple (section below), and the progression changes with it.</p>"""),

("Special cases: the exit year, married couples and missed years",
 """<p><strong>Retirement in 2026 or 2027:</strong> In the year employment ends you may pay in the full annual contribution one last time – but the payment must be made <em>during the period of employment</em> (Art. 7 para. 4 OPV 3; SG tax manual). From the last working day onwards, banks and insurers no longer accept contributions. Someone retiring end of January 2027 with 2026 room left should therefore pay <em>before</em> the exit – and check whether the 2026 contribution is already fully made.</p>
<p><strong>Married couples and registered partnerships:</strong> The entitlement is strictly individual. Both spouses need their own AHV-subject income and their own 3a account; then <strong>two times CHF 7,258</strong> (CHF 14,516 total) is available for 2026. A person without own employment income has no personal deduction entitlement (FSO; ESTV Circular Letter No. 18a) – there is no joint entitlement from the partner's income.</p>
<p><strong>Missed years from 2025:</strong> New rules allow gaps from 2025 onwards to be closed retroactively – up to ten years back, first possible in the 2026 tax year, subject to strict conditions (among others, the current maximum must be paid in full; FSO, Circular Letter No. 18a). Important: the retroactive buy-in is a <em>second, separate regime</em> alongside the ordinary 2026 contribution – details in the article <a href="saeule-3a-nachzahlen.html">Retroactive pillar 3a buy-in 2026</a>.</p>
<p><strong>Practical tip:</strong> As a couple, check both accounts separately – often one maximum is already exhausted while the other still has room by mid-December. The money usually is there; the deadline applies per person.</p>"""),

("Checklist: how your pillar 3a payment safely lands in your 2026 taxes",
 """<ul>
<li><strong>Fix the amount:</strong> CHF 7,258 with pension-fund affiliation; without, 20% of employment income up to CHF 36,288 (ceiling reached at an income of CHF 181,440).</li>
<li><strong>Keep the deadline:</strong> what counts is the irrevocable credit to the 3a account by <strong>31 December 2026</strong> (a Thursday) – instruct the transfer a few days early, not on the day itself.</li>
<li><strong>Verify the credit:</strong> check the foundation's December statement (date/value date) and keep the payment confirmation for the tax return.</li>
<li><strong>Check the special cases:</strong> exit year (pay before employment ends!), the partner's second account, any retroactive buy-in for 2025.</li>
<li><strong>See the effect:</strong> calculate the saving with the <a href="3a-rechner.html">3a calculator</a> – by canton it ranges from about CHF 834 to CHF 2,041 on the full 2026 maximum.</li>
</ul>
<p>Whoever misses the 2026 deadline <strong>cannot</strong> «add it in January» – the ordinary contribution is simply lost for tax year 2026. For larger amounts, a pending retirement or a planned move, a preliminary check by a verified professional is worthwhile: <a href="kontakt.html">request non-binding advice</a>.</p>"""),
]

# ---- FRANÇAIS ----
FR = [
("Montant maximal 2026 : CHF 7’258 avec caisse de pension – 20 % jusqu’à CHF 36’288 sans",
 """<p>Pour l’année fiscale 2026, les plafonds restent identiques à 2025, comme le confirme l’OFAS dans sa vue officielle « Montants valables dès le 1er janvier 2026 » : les salariés affiliés à une institution de prévoyance (2e pilier) peuvent verser <strong>CHF 7’258</strong>. Les actifs sans caisse de pension – typiquement de nombreux indépendants – ont droit au « grand » pilier 3a : <strong>20 % du revenu net de l’activité lucrative, au maximum CHF 36’288</strong> (art. 7 OPV 3 ; OFAS). Ce qui compte, c’est l’affiliation réelle, et non l’intitulé du contrat : le gérant de Sàrl ou le cadre dispensé affilié à une caisse de pension reste au petit montant.</p>
<p>Les montants découlent de la limite supérieure LPP (8 % et 40 % de celle-ci) et n’évoluent pas chaque année. La prochaine hausse est déjà décidée : dès le <strong>1er janvier 2027</strong>, les plafonds passent à <strong>CHF 7’373</strong> avec caisse de pension et <strong>CHF 36’864</strong> sans (communiqué de presse AFC/admin.ch du 5 octobre 2026). Cela ne change rien pour votre déclaration 2026 – et pour la planification, une seule chose : qui verse en 2026 et en 2027 utilise CHF 7’258 <em>et</em> CHF 7’373, chacun dans son année. L’argument « l’année prochaine le montant est plus élevé, donc attendre » ne tient pas fiscalement, car toute cotisation n’est déductible que dans l’année de son avoir en compte.</p>
<p><strong>Conseil pratique :</strong> vérifiez le solde disponible sur votre compte 3a avant de virer – les versements déjà effectués durant l’année sont déduits du maximum, et le rattrapage ultérieur obéit à ses propres règles (voir plus bas).</p>"""),

("Quel délai compte vraiment : l’avoir en compte irrévocable – pas l’ordre de virement",
 """<p>Le point décisif est l’arrivée, pas le bouton d’envoi : les cotisations doivent être <strong>payées dans l’année fiscale</strong>. Les cantons sont unanimes dans leurs mémentos fiscaux – la déduction n’est admise que si le versement est parvenu <strong>de manière irrévocable et effective en fortune d’ici au 31 décembre de l’année concernée au plus tard</strong> (mémentaire fiscal SG, art. 33 LIFD ; le Steuerbuch bâlois 29 n° 14 dit la même chose). Si votre compte courant est débité le 31.12 mais que le compte 3a n’est crédité que le 4 janvier, la déduction tombe dans l’année fiscale 2027 – et est définitivement perdue pour 2026. Rien ne se « rectifie » après clôture de l’année.</p>
<p>Le calendrier 2026 aide et trompe à la fois : <strong>le 31 décembre 2026 est un jeudi</strong>, et le vendredi suivant (Jour de l’An) est férié – le jeudi est donc réellement le dernier jour bancaire ordinaire de l’année. Les virements électroniques nationaux passés dans le délai de traitement de la banque sont en principe valorisés le jour même, mais banques et fondations de prévoyance appliquent parfois des dates limites internes plus tôt le 31. Et qui compte sur un <strong>ordre permanent</strong> exécuté le 31.12 gagnera à l’anticiper : en fin d’année, la date de valeur dépend de la chronologie de traitement interne de l’établissement.</p>
<p><strong>Conseil pratique :</strong> ne donnez pas l’ordre le jour de l’échéance même, mais d’ici au <strong>lundi 28 décembre</strong> au plus tard (mieux : début décembre), et contrôlez sur le relevé de la fondation que la <strong>date de valeur est le 31.12.2026 ou antérieure</strong>. Une confirmation écrite du versement par la banque suffit en général à l’autorité fiscale.</p>"""),

("Exemple chiffré : ce que le versement intégral rapporte réellement",
 """<p>Calculons avec le moteur fiscal de ce site (identique au calculateur officiel de l’AFC, année 2026) : Anna, 34 ans, célibataire, vit et travaille dans le canton de Zurich et est affiliée à une caisse de pension. Son revenu imposable 2026 s’élève à <strong>CHF 73’000</strong> (après cotisations sociales et déduction forfaitaire de frais professionnels), sa fortune hors pilier 3a est modeste. Elle verse le montant maximal de CHF 7’258 et abaisse son revenu imposable à CHF 65’742.</p>
<table><thead><tr><th>Prélèvement (canton ZH, 2026)</th><th>Sans versement 3a</th><th>Avec CHF 7’258</th></tr></thead><tbody>
<tr><td>Impôt fédéral direct</td><td>CHF 1’058</td><td>CHF 841</td></tr>
<tr><td>Impôt cantonal et communal (multiplicateur moyen)</td><td>CHF 8’076</td><td>CHF 6’827</td></tr>
<tr><td><strong>Total</strong></td><td><strong>CHF 9’158</strong></td><td><strong>CHF 7’692</strong></td></tr>
</tbody></table>
<p>Anna économise <strong>CHF 1’466</strong> – environ 20,2 % du versement, répartis en CHF 217 d’impôt fédéral et CHF 1’249 d’impôt cantonal et communal. S’y ajoute un second avantage : l’avoir 3a est <strong>exempt de l’impôt sur la fortune</strong> et ses intérêts sont exonérés. La prestation de retraite elle-même est imposée plus tard à un taux réduit – d’autant plus intéressant que le taux marginal actuel est élevé (échelonnement des retraits : <a href="saeule-3a-bezug-staffeln.html">Pilier 3a : échelonner les retraits</a>).</p>
<p><strong>Conseil pratique :</strong> vos chiffres sont différents ? Le <a href="3a-rechner.html">calculateur 3a</a> affiche l’économie et votre plafond personnel – impôt fédéral, cantonal et communal compris.</p>"""),

("Comparaison intercantonale : même versement – économie entre CHF 834 (ZG) et CHF 2’041 (NE)",
 """<p>Parce que les taux cantonaux et communaux divergent fortement, le rendement d’un même versement varie de plus du simple au double. Le tableau montre l’effet fiscal de CHF 7’258 pour Anna (célibataire, revenu imposable CHF 73’000, chaque canton avec le multiplicateur communal moyen ; impôt fédéral direct inclus) :</p>
<table><thead><tr><th>Canton</th><th>Économie totale</th><th>en % du versement</th></tr></thead><tbody>""" + canton_table(2) + """</tbody></table>
<p class="muted">Hypothèses : barèmes 2026, célibataire, sans enfants, revenu imposable CHF 73’000, multiplicateur communal moyen, sans impôt ecclésiastique. Les valeurs individuelles diffèrent – taux marginal et commune sont décisifs. Calculé avec le moteur du calculateur AFC (revérifiez : <a href="rechner.html">calculateur d’impôts</a>).</p>
<div class="cta-mid"><strong>Votre versement en vaut-il la peine – concrètement ?</strong> Calculez avec vos vrais chiffres plutôt que des moyennes : <a href="3a-rechner.html">ouvrir le calculateur 3a</a> · <a href="rechner.html">calculateur fédéral/cantonal/communal</a> · ou faites vérifier votre stratégie de fin d’année par une personne qualifiée vérifiée : <a href="kontakt.html">demander un conseil</a>.</div>
<p>L’éventail a une conséquence pratique : dans les cantons à forte progressivité (Neuchâtel, Bâle-Campagne, Fribourg, Genève), l’économie atteint près d’un quart du versement ; à Zoug ou en Schwytz, un peu plus d’un dixième. Un mariage ou un changement de domicile remet l’arithmétique à zéro – la décision 3a fait donc partie de la planification annuelle, pas d’une routine de décembre.</p>
<p><strong>Conseil pratique :</strong> si vous déménagez ou approchez d’une date de mariage, calculez les deux scénarios – un couple marié dispose de deux plafonds (section ci-dessous), et la progressivité change avec eux.</p>"""),

("Cas particuliers : année de départ, couples mariés et années manquées",
 """<p><strong>Départ à la retraite en 2026 ou 2027 :</strong> l’année où cesse l’activité lucrative, le plein montant annuel peut encore être versé une dernière fois – mais le paiement doit impérativement intervenir <em>pendant la durée des rapports de travail</em> (art. 7 al. 4 OPV 3 ; mémorial fiscal SG). Dès le dernier jour de travail, banques et assurances n’acceptent plus de cotisations. Qui part fin janvier 2027 avec de la marge 2026 versera donc <em>avant</em> le départ – et vérifiera que la cotisation 2026 est bien déjà complète.</p>
<p><strong>Couples mariés et partenariats enregistrés :</strong> le droit est strictement individuel. Les deux époux doivent disposer d’un revenu propre soumis à l’AVS et de leur propre compte 3a ; sont alors disponibles en 2026 <strong>deux fois CHF 7’258</strong> (total CHF 14’516). Sans revenu d’activité propre, pas de droit personnel à la déduction (OFAS ; circulaire AFC n° 18a) – le revenu du partenaire ne constitue pas un pot commun.</p>
<p><strong>Années manquées dès 2025 :</strong> les lacunes à partir de 2025 peuvent désormais être comblées rétroactivement – jusqu’à dix ans en arrière, la première fois pour l’année fiscale 2026, sous conditions strictes (notamment le versement intégral du maximum courant ; OFAS, circulaire n° 18a). Important : le rachat ultérieur est un <em>second régime distinct</em> à côté de la cotisation ordinaire 2026 – détails et exemple dans l’article <a href="saeule-3a-nachzahlen.html">Pilier 3a : rattraper 2026</a>.</p>
<p><strong>Conseil pratique :</strong> en couple, vérifiez les deux comptes séparément – souvent le maximum de l’un est déjà épuisé tandis que l’autre présente encore de la marge à mi-décembre. L’argent est généralement là ; le délai s’apprécie par personne.</p>"""),

("Check-list : comment votre versement 3a atterrit sûrement dans les impôts 2026",
 """<ul>
<li><strong>Fixer le montant :</strong> CHF 7’258 avec affiliation à une caisse de pension ; sans, 20 % du revenu de l’activité lucrative jusqu’à CHF 36’288 (plafond atteint dès CHF 181’440 de revenu).</li>
<li><strong>Tenir le délai :</strong> seule compte l’avoir en compte irrévocable sur le 3a au <strong>31.12.2026</strong> (un jeudi) – donnez l’ordre quelques jours avant, pas le jour même.</li>
<li><strong>Vérifier la valeur :</strong> contrôlez le relevé de décembre de la fondation (date de valeur) et conservez l’attestation de versement pour la déclaration.</li>
<li><strong>Vérifier les cas particuliers :</strong> année de départ (payer avant la fin de l’activité !), deuxième compte du ou de la partenaire, éventuel rachat rétroactif 2025.</li>
<li><strong>Voir l’effet :</strong> calculez l’économie avec le <a href="3a-rechner.html">calculateur 3a</a> – selon le canton, entre environ CHF 834 et CHF 2’041 sur le maximum 2026 complet.</li>
</ul>
<p>Qui rate l’échéance 2026 <strong>ne peut pas</strong> « l’ajouter en janvier » – la cotisation ordinaire tombe purement et simplement pour l’année fiscale 2026. Pour des montants importants, un départ proche ou un déménagement prévu, un examen préalable par une personne qualifiée vérifiée vaut la peine : <a href="kontakt.html">demander un conseil sans engagement</a>.</p>"""),
]

# ---- ITALIANO ----
IT = [
("Importo massimo 2026: CHF 7’258 con cassa pensione – 20 % fino a CHF 36’288 senza",
 """<p>Per l’anno fiscale 2026 i massimali restano identici al 2025, come conferma l’UFS nella sua panoramica ufficiale «Importi validi dal 1° gennaio 2026»: i dipendenti affiliati a un istituto di previdenza (2° pilastro) possono versare <strong>CHF 7’258</strong>. Gli attivi senza cassa pensione – tipicamente molti indipendenti – hanno diritto al «grande» contributo: <strong>il 20 % del reddito netto dell’attività lucrativa, al massimo CHF 36’288</strong> (art. 7 OPV 3; UFS). Conta l’affiliazione effettiva, non il titolo del contratto: l’amministratore di una Sagl o il quadro esonerato ma affiliato a una cassa pensione resta sul piccolo importo.</p>
<p>Gli importi si collegano all’importo limite superiore LPP (8 % e 40 % dello stesso) e non si muovono ogni anno. Il prossimo aumento è già deciso: dal <strong>1° gennaio 2027</strong> i massimali salgono a <strong>CHF 7’373</strong> con cassa pensione e <strong>CHF 36’864</strong> senza (comunicato media AFC/admin.ch del 5 ottobre 2026). Per la dichiarazione 2026 ciò non cambia nulla – e per la pianificazione significa solo questo: chi versa nel 2026 e nel 2027 sfronda CHF 7’258 <em>e</em> CHF 7’373, ciascuno nella propria annata. L’argomento «l’anno prossimo l’importo è più alto, quindi aspetto» non regge fiscalmente, perché ogni contributo è deducibile soltanto nell’anno dell’accredito.</p>
<p><strong>Suggerimento pratico:</strong> verifichi l’importo residuo disponibile sul conto 3a prima di ordinare il versamento – i versamenti già effettuati nell’anno sono scalati dal massimale e il recupero successivo segue regole proprie (vedi sotto).</p>"""),

("Quale scadenza conta davvero: l’accredito irrevocabile – non l’ordine di pagamento",
 """<p>Il punto decisivo è l’arrivo, non il tasto d’invio: i contributi devono essere <strong>versati entro l’anno fiscale</strong>. I manuali cantonali lo affermano in modo uniforme: la deduzione è ammessa soltanto se il versamento è giunto <strong>in modo irrevocabile e patrimonialmente efficace al conto di previdenza entro il 31 dicembre dell’anno considerato</strong> (manuale fiscale SG, art. 33 DIF; il Steuerbuch di Basilea Campagna 29 n. 14 dice lo stesso). Se il conto corrente è addebitato il 31.12 ma il conto 3a è accreditato solo il 4 gennaio, la deduzione cade nell’anno fiscale 2027 – e per il 2026 è persa definitivamente. Dopo la chiusura d’anno non si può più «correggere nulla».</p>
<p>Il calendario 2026 aiuta e inganna al tempo stesso: <strong>il 31 dicembre 2026 è un giovedì</strong> e il venerdì successivo (Capodanno) è festivo – il giovedì è dunque davvero l’ultimo giorno bancario ordinario dell’anno. I bonifici elettronici nazionali disposti entro l’orario di accettazione della banca sono di regola valorizzati in pari data, ma banche e fondazioni di previdenza applicano a volte scadenze interne anticipate al 31.12. Chi ha un <strong>ordine permanente</strong> per il 31.12 farà meglio ad anticiparlo: a fine anno la data di valore dipende dalla sequenza di lavorazione interna dell’istituto.</p>
<p><strong>Suggerimento pratico:</strong> non disponga il versamento il giorno stesso della scadenza, ma entro <strong>lunedì 28 dicembre</strong> al più tardi (meglio: inizio dicembre) e controlli sull’estratto della fondazione che la <strong>data di valore sia il 31.12.2026 o anteriore</strong>. Per l’autorità fiscale in genere basta la conferma scritta del versamento.</p>"""),

("Esempio di calcolo: quanto rende davvero il versamento integrale",
 """<p>Calcoliamo con il motore fiscale di questo sito (identico al calcolatore ufficiale AFC, anno 2026): Anna, 34 anni, nubile, vive e lavora nel canton Zurigo ed è affiliata a una cassa pensione. Il suo reddito imponibile 2026 ammonta a <strong>CHF 73’000</strong> (dopo contributi sociali e forfait per le spese professionali), la fortuna fuori pilastro 3a è modesta. Versa l’importo massimo di CHF 7’258 e riduce il reddito imponibile a CHF 65’742.</p>
<table><thead><tr><th>Prelievo (canton ZH, 2026)</th><th>Senza versamento 3a</th><th>Con CHF 7’258</th></tr></thead><tbody>
<tr><td>Imposta federale diretta</td><td>CHF 1’058</td><td>CHF 841</td></tr>
<tr><td>Imposta cantonale e comunale (moltiplicatore medio)</td><td>CHF 8’076</td><td>CHF 6’827</td></tr>
<tr><td><strong>Totale</strong></td><td><strong>CHF 9’158</strong></td><td><strong>CHF 7’692</strong></td></tr>
</tbody></table>
<p>Anna risparmia <strong>CHF 1’466</strong> – circa il 20,2 % del versamento, ripartiti in CHF 217 di imposta federale e CHF 1’249 di imposta cantonale e comunale. Si aggiunge un secondo vantaggio: l’avere 3a è <strong>esente dall’imposta sulla fortuna</strong> e gli interessi sono esenti d’imposta. La prestazione futura è tassata separatamente a un’aliquota ridotta – per questo il versamento conviene tanto più quanto più alta è l’aliquota marginale odierna (prelievi scaglionati: <a href="saeule-3a-bezug-staffeln.html">Prelievo pilastro 3a: scaglionare</a>).</p>
<p><strong>Suggerimento pratico:</strong> i suoi numeri sono diversi? Il <a href="3a-rechner.html">calcolatore 3a</a> mostra risparmio e massimale personali – imposta federale, cantonale e comunale comprese.</p>"""),

("Panoramica cantonale: stesso versamento – risparmio tra CHF 834 (ZG) e CHF 2’041 (NE)",
 """<p>Poiché le aliquote cantonali e comunali divergono sensibilmente, il rendimento di uno stesso versamento varia di oltre il doppio. La tabella mostra l’effetto fiscale di CHF 7’258 per Anna (single, reddito imponibile CHF 73’000, ogni cantone con il moltiplicatore comunale medio; imposta federale diretta inclusa):</p>
<table><thead><tr><th>Cantone</th><th>Risparmio totale</th><th>in % del versamento</th></tr></thead><tbody>""" + canton_table(3) + """</tbody></table>
<p class="muted">Ipotesi: tariffe 2026, single, senza figli, reddito imponibile CHF 73’000, moltiplicatore comunale medio, senza imposta ecclesiastica. I valori individuali differiscono – contano aliquota marginale e comune. Calcolato con il motore del calcolatore AFC (rivverifichi: <a href="rechner.html">calcolatore d’imposta</a>).</p>
<div class="cta-mid"><strong>Il suo versamento conviene – concretamente?</strong> Calcoli con i suoi numeri veri, non con medie: <a href="3a-rechner.html">aprire il calcolatore 3a</a> · <a href="rechner.html">calcolatore imposta federale/cantonale/comunale</a> · oppure faccia esaminare la sua strategia di fine anno da una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza</a>.</div>
<p>La forbice ha una conseguenza pratica: nei cantoni a forte progressività (Neuchâtel, Basilea Campagna, Friburgo, Ginevra) il rimborso sfiora un quarto del versamento; a Zugo o Svitto poco più di un decimo. Un matrimonio o un cambio di domicilio azzera l’aritmetica – la decisione 3a è dunque parte della pianificazione annuale, non una routine di dicembre.</p>
<p><strong>Suggerimento pratico:</strong> se trasloca o si avvicina a una data di matrimonio, calcoli entrambi gli scenari – una coppia sposata dispone di due massimali (sezione sotto), e cambia anche la progressione.</p>"""),

("Casi particolari: anno di uscita, coppie sposate e anni saltati",
 """<p><strong>Pensionamento 2026 o 2027:</strong> nell’anno in cui cessa l’attività lucrativa il contributo annuo integrale può essere versato l’ultima volta – ma il pagamento deve avvenire imperativamente <em>durante il rapporto di lavoro</em> (art. 7 cpv. 4 OPV 3; manuale fiscale SG). Dall’ultimo giorno di lavoro banche e assicurazioni non accettano più contributi. Chi esce a fine gennaio 2027 con margine 2026 versi dunque <em>prima</em> dell’uscita – e verifichi che il contributo 2026 sia già integralmente versato.</p>
<p><strong>Coppie sposate e unioni registrate:</strong> il diritto è rigorosamente individuale. Entrambi i coniugi necessitano di un proprio reddito soggetto all’AVS e di un proprio conto 3a; per il 2026 sono allora disponibili <strong>due volte CHF 7’258</strong> (totale CHF 14’516). Senza reddito proprio non sorge alcun diritto personale alla deduzione (UFS; circolare AFC n. 18a) – il reddito del partner non crea un contenitore comune.</p>
<p><strong>Anni saltati dal 2025:</strong> ora le lacune a partire dal 2025 possono essere colmate retroattivamente – fino a dieci anni indietro, per la prima volta nell’anno fiscale 2026, a condizioni severe (fra l’altro il massimale corrente deve essere versato integralmente; UFS, circolare n. 18a). Importante: il riscatto successivo è un <em>secondo regime distinto</em> accanto al contributo ordinario 2026 – dettagli ed esempio nell’articolo <a href="saeule-3a-nachzahlen.html">Pilastro 3a: colmare la lacuna 2026</a>.</p>
<p><strong>Suggerimento pratico:</strong> in coppia verifichi i due conti separatamente – spesso il massimale dell’uno è già esaurito mentre l’altro presenta ancora margine a metà dicembre. I soldi di norma ci sono; la scadenza vale per persona.</p>"""),

("Check-list: come il suo versamento 3a arriva in sicurezza nelle imposte 2026",
 """<ul>
<li><strong>Definire l’importo:</strong> CHF 7’258 con affiliazione alla cassa pensione; senza, il 20 % del reddito dell’attività lucrativa fino a CHF 36’288 (tetto raggiunto da CHF 181’440 di reddito).</li>
<li><strong>Rispettare il termine:</strong> conta l’accredito irrevocabile sul conto 3a entro il <strong>31.12.2026</strong> (giovedì) – disponga il bonifico qualche giorno prima, non il giorno stesso.</li>
<li><strong>Controllare l’accredito:</strong> verifichi l’estratto di dicembre della fondazione (data di valore) e conservi l’attestazione di versamento per la dichiarazione.</li>
<li><strong>Verificare i casi particolari:</strong> anno di uscita (versare prima della fine dell’attività!), secondo conto del partner, eventuale riscatto retroattivo 2025.</li>
<li><strong>Vedere l’effetto:</strong> calcoli il risparmio con il <a href="3a-rechner.html">calcolatore 3a</a> – per cantone varia da circa CHF 834 a CHF 2’041 sul massimale 2026 integrale.</li>
</ul>
<p>Chi manca la scadenza 2026 <strong>non può</strong> «aggiungerla a gennaio» – il contributo ordinario per l’anno fiscale 2026 è semplicemente perduto. Per importi rilevanti, un’uscita prossima o un trasloco in programma vale la pena un esame preventivo di una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza senza impegno</a>.</p>"""),
]

CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["saeule-3a-nachzahlen.html", "saeule-3a-bezug-staffeln.html", "3a-rechner.html"]

os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
