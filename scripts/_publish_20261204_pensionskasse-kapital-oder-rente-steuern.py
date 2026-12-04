#!/usr/bin/env python3
# Build pensionskasse-kapital-oder-rente-steuern in de/en/fr/it via article_template.
# (Pino request 2026-12-04: "PK Kapitalbezug anstatt Rente".)
# Worked example computed against scripts/tax_engine.js (ESTV-parity engine, 2026):
#   federal tariff single 100k = CHF 2'684.35, 400k = CHF 39'303 ; capital tax = 1/5 of tariff (Art. 38 II DBG).
#   Pension side: CHF 400'000 x 6.8% (Mindestumwandlungssatz, Art. 14 II BVG) = CHF 27'200/yr.
# Legal facts claim-checked vs official fedlex text (SR 831.40 / SR 642.11): Art. 37 I-IV, Art. 37a, Art. 14 II.
# Number style: DE/FR/IT comma decimal + apostrophe thousands; EN dot decimal + comma thousands.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at

SLUG = "pensionskasse-kapital-oder-rente-steuern"

DBG = "https://www.fedlex.admin.ch/eli/cc/1991/1184_1184_1184/"
BVG = "https://www.fedlex.admin.ch/eli/cc/1983/797_797_797/"
WL  = "https://www.estv.admin.ch/dam/{d}/sd-web/oQ0wWcDmCJTS/2a-2026-{l}.pdf"
EP27 = "https://www.efd.admin.ch/dam/de/sd-web/RNU8WrkGOw4d/botschaft-entlastungspaket-2027-de.pdf"

SRC = {
 "de": [(DBG+"de", "DBG (SR 642.11): Art. 22 – steuerbare Einkünfte; Art. 38 – Kapitalleistungen aus Vorsorge, gesondert zu einem Fünftel des Tarifs"),
        (BVG+"de", "BVG (SR 831.40): Art. 14 – Mindestumwandlungssatz 6,8 %; Art. 37 – Rente als Regelfall, Viertel als Kapitalabfindung; Art. 37a – Zustimmung des Ehegatten"),
        (WL.format(d="de", l="de"), "ESTV: Wegleitung zur Steuererklärung für natürliche Personen 2026 – Kapitalleistungen aus Vorsorge"),
        (EP27, "EFD: Botschaft zum Entlastungspaket 2027 (geplante Erhöhung der Kapitalleistungsbesteuerung)")],
 "en": [(DBG+"en", "Federal Act on Direct Federal Tax (SR 642.11): Art. 22 – taxable income; Art. 38 – pension lump sums taxed separately at one-fifth of the tariff"),
        (BVG+"en", "Federal Pension Act (SR 831.40): Art. 14 – minimum conversion rate 6.8%; Art. 37 – pension as the rule, one quarter as a lump sum; Art. 37a – spousal consent"),
        (WL.format(d="de", l="en"), "ESTV: Tax return guide for natural persons 2026 – capital payments from pension provision"),
        (EP27, "Federal Finance Department: Message on the 2027 relief package (planned increase of capital-payment taxation)")],
 "fr": [(DBG+"fr", "LIFD (SR 642.11) : art. 22 – revenus imposables ; art. 38 – prestations en capital de prévoyance, imposées séparément au cinquième du tarif"),
        (BVG+"fr", "LPP (SR 831.40) : art. 14 – taux de conversion minimum 6,8 % ; art. 37 – la rente comme règle, un quart en capital ; art. 37a – consentement du conjoint"),
        (WL.format(d="fr", l="fr"), "AFC : Guide de déclaration d'impôt pour personnes physiques 2026 – prestations en capital de prévoyance"),
        (EP27, "DFF : Message relatif au paquet de décharges 2027 (augmentation prévue de l'imposition des prestations en capital)")],
 "it": [(DBG+"it", "LIFD (SR 642.11): art. 22 – reddito imponibile; art. 38 – prestazioni in capitale della previdenza, tassate separatamente a un quinto del tariffario"),
        (BVG+"it", "LPP (SR 831.40): art. 14 – tasso di conversione minimo 6,8%; art. 37 – la rendita come regola, un quarto in capitale; art. 37a – consenso del coniuge"),
        (WL.format(d="it", l="it"), "AFC: Guida alla dichiarazione per persone fisiche 2026 – prestazioni in capitale della previdenza"),
        (EP27, "DFF: Messaggio sul pacchetto di sgombero 2027 (aumento previsto dell'imposizione delle prestazioni in capitale)")],
}

TITLE = {
 "de": "Pensionskasse: Kapitalbezug anstatt Rente – die Steuerentscheidung",
 "en": "Pension fund: lump sum instead of pension – the tax decision",
 "fr": "Caisse de pension : capital plutôt que rente – la décision fiscale",
 "it": "Cassa pensione: capitale invece di rendita – la decisione fiscale",
}

META = {
 "de": "PK-Rente voll als Einkommen steuerbar, Kapitalbezug gesondert zum Fünftel-Tarif (Art. 38 DBG): Rechenweg, Viertel-Recht, Staffelung und typische Fehler im Vergleich.",
 "en": "Pension fully taxable as income, lump sum taxed separately at one-fifth of the tariff (Art. 38 DTA): how to calculate, the quarter right, staggering and common comparison mistakes.",
 "fr": "Rente entièrement imposable, capital imposé séparément au cinquième du tarif (art. 38 LIFD) : calcul, droit au quart, échelonnement et erreurs de comparaison fréquentes.",
 "it": "Rendita interamente tassabile, capitale tassato a parte un quinto del tariffario (art. 38 LIFD): calcolo, diritto al quarto, scaglioni ed errori di confronto frequenti.",
}

# ============================ DEUTSCH ============================
DE = [
("Rente oder Kapital: zwei unterschiedliche Steuerlogiken",
 """<p>Bei der Pensionierung entscheidet die Pensionskasse nicht nur über die Form der Auszahlung – es entscheidet sich auch die Steuerlast. Eine <strong>Altersrente</strong> aus der beruflichen Vorsorge ist <strong>zu 100 Prozent steuerbares Einkommen</strong> (Art. 22 Abs. 1 DBG) – genauso wie die AHV-Rente. Sie unterliegt Ihrem persönlichen, progressiven Grenzsteuersatz, wird mit übrigen Einkünften (Zinsen, Mieten, eventueller Partnerrente) zusammen veranlagt und steigt mit jedem Jahr, das Sie leben.</p>
<p>Ein <strong>Kapitalbezug</strong> folgt anderen Regeln: Kapitalleistungen aus der Vorsorge werden <strong>gesondert besteuert</strong> (Art. 38 Abs. 1 DBG), unterliegen stets einer vollen Jahressteuer und werden für das Steuerjahr festgesetzt, in dem sie zufliesst (Abs. 1bis). Die Steuer wird <strong>zu einem Fünftel der Tarife</strong> nach Artikel 36 berechnet (Abs. 2); Sozialabzüge werden <strong>nicht</strong> gewährt (Abs. 3). Die Auszahlung zählt nicht zum ordentlichen Einkommen und treibt dieses nicht in eine höhere Progression. Für Steuerpflichtige mit Wohnsitz in der Schweiz gibt es keinen Quellenabzug: Die Kasse meldet die Leistung (Art. 129 DBG), Sie erhalten eine separate Steuerverfügung.</p>
<p><strong>Praxistipp:</strong> Die mildere Kapitalbesteuerung ist nur ein Faktor. Über den gesamten Vergleich entscheidet, was Sie an lebenslanger Rente und Hinterbliebenenschutz dafür abgeben. Ihre Zahlen zeigt der <a href="bezugsrechner.html">Kapitalbezugsrechner</a>.</p>"""),

("Wie viel Kapital Sie verlangen können – das Viertel-Recht und die Reglemente",
 """<p>Der Gesetzgeber sieht die Rente als Regelfall vor: Alters-, Hinterlassenen- und Invalidenleistungen werden «in der Regel als Rente ausgerichtet» (Art. 37 Abs. 1 BVG). Trotzdem haben Sie Spielraum:</p>
<ul>
<li><strong>Ein Viertel als gesetzlicher Anspruch:</strong> Die versicherte Person kann verlangen, dass ihr <strong>ein Viertel ihres Altersguthabens</strong> als einmalige Kapitalabfindung ausgerichtet wird (Art. 37 Abs. 2 BVG) – ohne dass das Reglement etwas vorsehen muss.</li>
<li><strong>Das Reglement kann mehr erlauben:</strong> Viele Pensionskassen sehen im Reglement die Wahl zwischen Rente und Kapital – bis zu <strong>100 Prozent</strong> des Altersguthabens (Art. 37 Abs. 4 lit. a BVG). Andere begrenzen den Anteil (typisch 25 Prozent). Massgebend ist <em>Ihr</em> Vorsorgereglement.</li>
<li><strong>Kleine Guthaben:</strong> Fällt die Rente unter <strong>10 Prozent der minimalen AHV-Vollrente</strong>, kann die Kasse statt der Rente eine Kapitalabfindung ausrichten (Art. 37 Abs. 3 BVG).</li>
</ul>
<p><strong>Zwei Fristen beachten:</strong> Das Reglement setzt eine Frist für die Geltendmachung der Kapitaloption (Art. 37 Abs. 4 lit. b BVG) – in der Praxis oft mehrere Monate vor der Pensionierung, schriftlich und in der Regel unwiderruflich. Und: Verheiratete Versicherte oder solche in eingetragener Partnerschaft benötigen für die Kapitalabfindung die <strong>schriftliche Zustimmung des Ehegatten</strong> (Art. 37a BVG); wird sie verweigert, kann das Zivilgericht angegangen werden.</p>"""),

("Der Rechenweg: die Bundessteuer auf den Kapitalbezug",
 """<p>Die Bundessteuer auf einen Kapitalbezug lässt sich in zwei Schritten berechnen: Sie schlagen den <strong>ordentlichen Tarif</strong> auf den ausbezahlten Betrag nach der ESTV-Tabelle 2026 nach (Grundtarif, event. Verheiratetentarif) – und nehmen <strong>einen Fünftel</strong> davon (Art. 38 Abs. 2 DBG). Rechenbeispiel bei einem Pensionskassenguthaben von <strong>CHF 400'000</strong> (Bund, alleinstehend):</p>
<table><thead><tr><th>Variante</th><th>Bemessung</th><th>Bundessteuer / Rente</th></tr></thead><tbody>
<tr><td><strong>Rente</strong> (ganz)</td><td>CHF 400'000 × 6,8 % (Mindestumwandlungssatz, Obligatorium)</td><td>CHF 27'200 pro Jahr – zu 100 % als Einkommen steuerbar</td></tr>
<tr><td><strong>Kapital</strong> – gesetzl. Minimum (25 %)</td><td>CHF 100'000 → Tarif CHF 2'684,35</td><td><strong>CHF 536,87</strong> einmalig (0,54 %); restliche CHF 300'000 als Rente CHF 20'400/yr</td></tr>
<tr><td><strong>Kapital</strong> – volle Auszahlung (falls Reglement)</td><td>CHF 400'000 → Tarif CHF 39'303</td><td><strong>CHF 7'860,60</strong> einmalig (1,97 %)</td></tr>
</tbody></table>
<p class="muted">Annahmen: ESTV-Tarif 2026, alleinstehend; Kantons- und Gemeindesteuern kommen dazu. Der Umwandlungssatz von 6,8 Prozent gilt für den Obligatoriumsteil; der überobligatorische Teil wird oft zu tieferen Sätzen (ca. 5,0–5,8 Prozent) umgerechnet – Ihre effektive Rente steht im Vorsorgeausweis.</p>
<p><strong>Kantonale Unterschiede:</strong> Kantone und Gemeinden erheben ihre eigene Steuer – einige mit eigenen reduzierten Sätzen (z. B. Basel-Stadt: 3 bis 8 Prozent je Tranche), andere als Bruchteil des ordentlichen Tarifs. Die Belastung fällt je nach Wohnsitz stark unterschiedlich aus: Berechnen Sie Ihr persönliches Total mit dem <a href="bezugsrechner.html">Kapitalbezugsrechner</a>.</p>
<p><strong>Praxistipp:</strong> Die einmalige Kapitalsteuer ist tief (bundeseffektiv rund 0,5 bis 2 Prozent). Aber: Die Rente fliesst lebenslang und umfasst auch den Hinterbliebenenschutz – das Kapital ist aufgebraucht oder investiert und unterliegt dann der Vermögenssteuer. Steuer allein entscheidet nicht.</p>"""),

("Staffelung: der Hebel – und die Zusammenrechnungs-Falle",
 """<p>Der Fünftel-Tarif ist <strong>progressiv</strong>: Ein grosses Einzel-Jahr kostet prozentual mehr als mehrere kleine Bezüge, über Jahre verteilt. Für die 2. Säule ist der Hebel begrenzt – die Kapitalleistung fällt bei der Pensionierung im Wesentlichen in einem Jahr an. Sie können das Timing aber beeinflussen:</p>
<ul>
<li><strong>Teilpensionierung:</strong> Viele Reglemente erlauben eine gestufte Pensionierung – das Kapital wird dann in mehreren Schritten (oft bis drei) um den Pensionszeitpunkt herum über mehrere Steuerjahre verteilt.</li>
<li><strong>Säule 3a koordinieren:</strong> 3a-Guthaben lassen sich über mehrere Konten und Jahre strecken (siehe <a href="saeule-3a-bezug-staffeln.html">Säule-3a-Bezug: gestaffelt auszahlen</a>). Achtung vor der Falle:</li>
</ul>
<p><strong>Die Zusammenrechnungs-Falle:</strong> Wer im <strong>gleichen Steuerjahr</strong> Kapitalleistungen aus der 2. Säule und aus der Säule 3a bezieht, addieren viele Kantone für den Sondertarif <strong>zusammen</strong> – Zürich («zusammengezählt und gesamthaft mit einer einzigen Jahressteuer erfasst»), Luzern, Basel-Stadt und andere. Der addierte Betrag rutscht in höhere Tarifstufen. Deshalb sollten Sie PK-Kapital und 3a-Bezüge zeitlich trennen und über mehrere Jahre verteilen.</p>
<p><strong>Praxistipp:</strong> Die Teilliquidation eines 3a-Kontos gilt steuerlich als Totalliquidation dieses Kontos (ESTV-Kreisschreiben 18a) – wer den Bezug staffeln will, muss frühzeitig mehrere 3a-Konten eröffnet haben.</p>"""),

("Vier typische Fehler beim Vergleich Rente versus Kapital",
 """<ul>
<li><strong>Fehler 1 – netto mit brutto vergleichen:</strong> Die Kapitalsteuer ist einmalig und mild; die Rentesteuer fällt jedes Jahr zu Ihrem Grenzsteuersatz an. Aber: Die Rente zahlt über die Lebenszeit mehr aus. Keine von beiden ist «besser» ohne eigene Berechnung.</li>
<li><strong>Fehler 2 – Hinterbliebenenschutz vergessen:</strong> Die Kapitalabfindung gilt als Abgeltung sämtlicher Ansprüche an der Kasse für diesen Teil – inklusive des Hinterbliebenenschutzes. Nach dem Tod wird die Rente für Ehegatte und Kinder weitergezahlt (gesetzliche Mindestrenten).</li>
<li><strong>Fehler 3 – Folgebesteuerung ignorieren:</strong> Bezogenes Kapital wird Privatvermögen: Es unterliegt der <strong>Vermögenssteuer</strong>, Erträge daraus dem Einkommensteuertarif (Kapitalgewinne bleiben für privates Vermögen steuerfrei). Die Rente selbst ist nicht vermögenssteuerbar.</li>
<li><strong>Fehler 4 – Fristen und Zusammenrechnen verpassen:</strong> Die Anmeldefrist für die Kapitaloption ist oft unwiderruflich; Bezüge aus PK und 3a im selben Jahr werden zusammengerechnet. Planen Sie beides im Voraus.</li>
</ul>"""),

("EP27: die Erhöhung ist vom Tisch – vorerst",
 """<p>Mit dem <strong>Entlastungspaket 2027 (EP27)</strong> hatte der Bundesrat eine progressivere Besteuerung von Kapitalbezügen aus der 2. Säule und der Säule 3a geplant – deutlich höhere Tarife für grosse Einmalbezüge. Der Ständerat lehnte die Massnahme in der Wintersession 2025 ab, im März 2026 fand sie auch im Nationalrat keine Mehrheit. Das Gesetz vom 20. März 2026 über das Entlastungspaket 2027 ist ohne Referendum rechtskräftig geworden – <strong>ohne</strong> Änderung der Kapitalleistungsbesteuerung.</p>
<p>Es gilt weiterhin die gesonderte Besteuerung zum reduzierten Fünftel-Tarif. Wer einen grossen Bezug plant, sollte vor der Entscheidung den aktuellen politischen Stand prüfen – eine neue Vorlage kann jederzeit wieder lanciert werden.</p>"""),

("Kurz gesagt",
 """<ul>
<li><strong>Rente:</strong> 100 % als Einkommen steuerbar (Art. 22 Abs. 1 DBG), progressiv zu Ihrem Satz, lebenslang plus Hinterbliebenenschutz.</li>
<li><strong>Kapital:</strong> gesondert zu einem Fünftel des Tarifs besteuert (Art. 38 DBG), einmalig, ohne Sozialabzüge; gesetzlicher Anspruch: ein Viertel (Art. 37 Abs. 2 BVG), das Reglement erlaubt oft mehr.</li>
<li><strong>Umrechnung:</strong> Mindestumwandlungssatz 6,8 % (Art. 14 Abs. 2 BVG) – CHF 400'000 ≈ CHF 27'200/yr.</li>
<li><strong>Staffelung:</strong> PK- und 3a-Bezüge im selben Jahr werden in vielen Kantonen zusammengerechnet – über mehrere Jahre verteilen.</li>
<li><strong>EP27:</strong> geplante Erhöhung abgelehnt; der reduzierte Tarif gilt weiter.</li>
</ul>
<p><strong>Jetzt rechnen:</strong> <a href="bezugsrechner.html">Kapitalbezugsrechner</a> (Bund + Kanton, mit Staffelungsvergleich) · <a href="3a-rechner.html">3a-Rechner</a> · oder lassen Sie Ihren Pensionsentscheid von einer geprüften Fachperson durchsehen: <a href="kontakt.html">Beratung anfragen</a>.</p>"""),
]

# ============================ ENGLISH ============================
EN = [
("Pension or lump sum: two different tax logics",
 """<p>At retirement, the pension fund decides not only the form of the payment – the tax burden is decided as well. An <strong>old-age pension</strong> from occupational provision is <strong>100 per cent taxable income</strong> (Art. 22 para. 1 DTA) – just like the AHV pension. It is subject to your personal progressive marginal rate, assessed together with other income (interest, rent, possibly a partner's pension), and grows with every year you live.</p>
<p>A <strong>lump-sum withdrawal</strong> follows different rules: capital payments from pension provision are <strong>taxed separately</strong> (Art. 38 para. 1 DTA), always subject to a full annual tax, fixed for the tax year in which they fall due (para. 1bis). The tax is calculated <strong>at one-fifth of the tariffs</strong> under Article 36 (para. 2); social deductions are <strong>not</strong> granted (para. 3). The payment does not count as ordinary income and does not push it into a higher progression bracket. For taxpayers resident in Switzerland there is no withholding at source: the fund reports the benefit (Art. 129 DTA), and you receive a separate tax assessment.</p>
<p><strong>Practical tip:</strong> The lighter capital taxation is only one factor. What decides the whole comparison is what you give up in lifelong pension and survivors' cover in return. The capital-withdrawal tax calculator shows your numbers.</p>"""),

("How much capital you can demand – the quarter right and the fund rules",
 """<p>The legislator envisions the pension as the standard case: old-age, survivors' and invalidity benefits are "as a rule paid as a pension" (Art. 37 para. 1 BVG). Nevertheless you have scope:</p>
<ul>
<li><strong>One quarter as a legal right:</strong> The insured person can demand that <strong>one quarter of their old-age balance</strong> be paid as a one-off capital settlement (Art. 37 para. 2 BVG) – without the fund rules having to provide for it.</li>
<li><strong>The rules can allow more:</strong> Many pension funds provide in their rules for the choice between pension and capital – up to <strong>100 per cent</strong> of the old-age balance (Art. 37 para. 4 lit. a BVG). Others cap the share (typically 25 per cent). Your own fund rules are decisive.</li>
<li><strong>Small balances:</strong> If the pension would fall below <strong>10 per cent of the minimum AHV full pension</strong>, the fund can pay a capital settlement instead of the pension (Art. 37 para. 3 BVG).</li>
</ul>
<p><strong>Note two deadlines:</strong> The fund rules set a period for exercising the capital option (Art. 37 para. 4 lit. b BVG) – in practice often several months before retirement, in writing and usually irrevocable. And: married insured persons or those in a registered partnership need the <strong>written consent of their spouse</strong> for the capital settlement (Art. 37a BVG); if it is refused, the civil court can be seized.</p>"""),

("The calculation: federal tax on the lump sum",
 """<p>Federal tax on a capital withdrawal is calculated in two steps: you look up the <strong>ordinary tariff</strong> on the withdrawn amount using the ESTV table 2026 (basic tariff, or married tariff) – and take <strong>one-fifth</strong> of it (Art. 38 para. 2 DTA). Worked example with a pension-fund balance of <strong>CHF 400,000</strong> (federal, single):</p>
<table><thead><tr><th>Variant</th><th>Assessment</th><th>Federal tax / pension</th></tr></thead><tbody>
<tr><td><strong>Pension</strong> (full)</td><td>CHF 400,000 × 6.8% (minimum conversion rate, mandatory part)</td><td>CHF 27,200 per year – 100% taxable as income</td></tr>
<tr><td><strong>Capital</strong> – legal minimum (25%)</td><td>CHF 100,000 → tariff CHF 2,684.35</td><td><strong>CHF 536.87</strong> one-off (0.54%); remaining CHF 300,000 as pension CHF 20,400/yr</td></tr>
<tr><td><strong>Capital</strong> – full withdrawal (if rules allow)</td><td>CHF 400,000 → tariff CHF 39,303</td><td><strong>CHF 7,860.60</strong> one-off (1.97%)</td></tr>
</tbody></table>
<p class="muted">Assumptions: ESTV tariff 2026, single; cantonal and communal taxes are added. The 6.8% conversion rate applies to the mandatory part; the excess part is often converted at lower rates (approx. 5.0–5.8%) – your effective pension is stated in the pension statement.</p>
<p><strong>Cantonal differences:</strong> Cantons and communes levy their own tax – some with special reduced rates (e.g. Basel-Stadt: 3 to 8% per tranche), others as a fraction of the ordinary rate. The burden varies significantly by residence: calculate your personal total with the <a href="bezugsrechner.html">capital-withdrawal tax calculator</a>.</p>
<p><strong>Practical tip:</strong> The one-off capital tax is low (federal effective approx. 0.5 to 2%). But: the pension flows for life and includes survivors' cover – the capital is used up or invested and then subject to wealth tax. Tax alone does not decide.</p>"""),

("Staggering: the lever – and the aggregation trap",
 """<p>The one-fifth tariff is <strong>progressive</strong>: a large single year costs proportionally more than several small withdrawals spread over years. For the second pillar the lever is limited – the capital payment falls at retirement essentially in one year. But you can influence the timing:</p>
<ul>
<li><strong>Partial retirement:</strong> Many fund rules allow a staged retirement – the capital is then paid in several steps (often up to three) around the retirement date, spread over multiple tax years.</li>
<li><strong>Coordinate pillar 3a:</strong> 3a balances can be spread over multiple accounts and years (see <a href="saeule-3a-bezug-staffeln.html">pillar 3a withdrawal: staggered payout</a>). Beware of the trap:</li>
</ul>
<p><strong>The aggregation trap:</strong> If you receive capital payments from the second pillar and from pillar 3a in the <strong>same tax year</strong>, many cantons <strong>add them together</strong> for the special tariff – Zurich ("added together and assessed as a whole with a single annual tax"), Lucerne, Basel-Stadt and others. The added-up amount slides into higher tariff brackets. Plan ahead: spread pension-fund capital and 3a withdrawals over different years.</p>
<p><strong>Practical tip:</strong> A partial withdrawal from a 3a account settles the whole account (ESTV circular letter 18a) – anyone who wants to stagger must have opened several 3a accounts early.</p>"""),

("Four typical mistakes when comparing pension vs. capital",
 """<ul>
<li><strong>Mistake 1 – comparing net to gross:</strong> The capital tax is one-off and mild; the pension tax falls every year at your marginal rate. But: the pension pays out more in total over a lifetime. Neither is "better" without your own calculation.</li>
<li><strong>Mistake 2 – forgetting survivors' cover:</strong> The capital settlement discharges all claims against the fund for that part – including survivors' cover. After death, the pension continues to be paid to spouse and children (statutory minimum pensions).</li>
<li><strong>Mistake 3 – ignoring subsequent taxation:</strong> Withdrawn capital becomes private assets: it is subject to <strong>wealth tax</strong>, and the income it generates to the income tax tariff (capital gains remain tax-free for private assets). The pension itself is not subject to wealth tax.</li>
<li><strong>Mistake 4 – missing deadlines and aggregation:</strong> The registration deadline for the capital option is often irrevocable; withdrawals from pension fund and 3a in the same year are added together. Plan both in advance.</li>
</ul>"""),

("EP27: the increase is off the table – for now",
 """<p>With the <strong>2027 relief package (EP27)</strong>, the Federal Council had planned a more progressive taxation of capital withdrawals from the second pillar and pillar 3a – significantly higher tariffs for large one-off payments. The Council of States rejected the measure in the winter session 2025; in March 2026 it also failed to find a majority in the National Council. The law of 20 March 2026 on the 2027 relief package entered into force without a referendum – <strong>without</strong> changing the taxation of capital payments.</p>
<p>The separate taxation at the reduced one-fifth tariff continues to apply. Anyone planning a large withdrawal should check the current political situation before deciding – a new proposal can be launched at any time.</p>"""),

("In short",
 """<ul>
<li><strong>Pension:</strong> 100% taxable as income (Art. 22 para. 1 DTA), progressive at your rate, for life plus survivors' cover.</li>
<li><strong>Capital:</strong> taxed separately at one-fifth of the tariff (Art. 38 DTA), one-off, without social deductions; legal right: one quarter (Art. 37 para. 2 BVG), the rules often allow more.</li>
<li><strong>Conversion:</strong> minimum conversion rate 6.8% (Art. 14 para. 2 BVG) – CHF 400,000 ≈ CHF 27,200/yr.</li>
<li><strong>Staggering:</strong> pension-fund and 3a withdrawals in the same year are added together in many cantons – spread over several years.</li>
<li><strong>EP27:</strong> planned increase rejected; the reduced tariff continues.</li>
</ul>
<p><strong>Calculate now:</strong> <a href="bezugsrechner.html">capital-withdrawal tax calculator</a> (federal + cantonal, with staggering comparison) · <a href="3a-rechner.html">3a calculator</a> · or have your retirement decision reviewed by a verified professional: <a href="kontakt.html">request advice</a>.</p>"""),
]

# ============================ FRANÇAIS ============================
FR = [
("Rente ou capital : deux logiques fiscales différentes",
 """<p>À la retraite, la caisse de pension ne décide pas seulement de la forme du versement – c'est aussi l'impôt qui en dépend. Une <strong>rente de vieillesse</strong> de la prévoyance professionnelle constitue un <strong>revenu imposable à 100 %</strong> (art. 22 al. 1 LIFD) – tout comme la rente AVS. Elle est soumise à votre taux marginal progressif, imposée en même temps que d'autres revenus (intérêts, loyers, éventuellement la rente du partenaire) et croît avec chaque année de votre vie.</p>
<p>Un <strong>retrait en capital</strong> suit d'autres règles : les prestations en capital de la prévoyance sont <strong>imposées séparément</strong> (art. 38 al. 1 LIFD), toujours soumises à un impôt annuel plein, fixé pour l'année fiscale au cours de laquelle elles échoient (al. 1bis). L'impôt est calculé <strong>au cinquième des tarifs</strong> selon l'article 36 (al. 2) ; les déductions sociales ne sont <strong>pas</strong> accordées (al. 3). Le versement ne compte pas comme revenu ordinaire et ne pousse pas celui-ci dans une progression supérieure. Pour les contribuables résidant en Suisse, il n'y a pas de retenue à la source : la caisse déclare la prestation (art. 129 LIFD) et vous recevez une vérification fiscale séparée.</p>
<p><strong>Conseil pratique :</strong> L'imposition réduite du capital n'est qu'un facteur. Ce qui décide de l'ensemble de la comparaison, c'est ce que vous abandonnez en rente à vie et en protection des survivants. Le calculateur d'impôt sur les prestations en capital montre vos chiffres.</p>"""),

("Combien de capital vous pouvez exiger – le droit au quart et les règlements",
 """<p>Le législateur prévoit la rente comme cas normal : les prestations de vieillesse, de survivants et d'invalidité sont « en règle versées sous forme de rente » (art. 37 al. 1 LPP). Vous disposez néanmoins de marge de manœuvre :</p>
<ul>
<li><strong>Un quart comme droit légal :</strong> La personne assurée peut exiger que <strong>un quart de son avoir de vieillesse</strong> lui soit versé sous forme d'indemnité capital unique (art. 37 al. 2 LPP) – sans que le règlement doit prévoir quoi que ce soit.</li>
<li><strong>Le règlement peut autoriser plus :</strong> Beaucoup de caisses de pension prévoient dans leur règlement le choix entre rente et capital – jusqu'à <strong>100 %</strong> de l'avoir de vieillesse (art. 37 al. 4 lit. a LPP). D'autres limitent la part (typiquement 25 %). Votre propre règlement de prévoyance est décisif.</li>
<li><strong>Petits avoirs :</strong> Si la rente tombe au-dessous de <strong>10 % de la rente AVS complète minimale</strong>, la caisse peut verser une indemnité en capital plutôt que la rente (art. 37 al. 3 LPP).</li>
</ul>
<p><strong>Deux délais à noter :</strong> Le règlement fixe un délai pour faire valoir l'option capital (art. 37 al. 4 lit. b LPP) – en pratique souvent plusieurs mois avant la retraite, par écrit et généralement irrévocable. Et : les personnes mariées ou vivant en partenariat enregistré ont besoin du <strong>consentement écrit du conjoint</strong> pour l'indemnité en capital (art. 37a LPP) ; en cas de refus, le tribunal civil peut être saisi.</p>"""),

("Le calcul : l'impôt fédéral sur le retrait en capital",
 """<p>L'impôt fédéral sur un retrait en capital se calcule en deux étapes : vous déterminez le <strong>tarif ordinaire</strong> applicable au montant retiré selon le tableau ESTV 2026 (tarif de base, voire tarif pour mariés) – et vous en prenez <strong>un cinquième</strong> (art. 38 al. 2 LIFD). Exemple avec un avoir de caisse de pension de <strong>CHF 400'000</strong> (fédéral, célibataire) :</p>
<table><thead><tr><th>Variante</th><th>Assiette</th><th>Impôt fédéral / rente</th></tr></thead><tbody>
<tr><td><strong>Rente</strong> (entière)</td><td>CHF 400'000 × 6,8 % (taux de conversion minimum, part obligatoire)</td><td>CHF 27'200 par an – imposable à 100 % comme revenu</td></tr>
<tr><td><strong>Capital</strong> – minimum légal (25 %)</td><td>CHF 100'000 → tarif CHF 2'684,35</td><td><strong>CHF 536,87</strong> unique (0,54 %) ; les CHF 300'000 restants en rente CHF 20'400/an</td></tr>
<tr><td><strong>Capital</strong> – retrait total (si le règlement le permet)</td><td>CHF 400'000 → tarif CHF 39'303</td><td><strong>CHF 7'860,60</strong> unique (1,97 %)</td></tr>
</tbody></table>
<p class="muted">Hypothèses : tarif ESTV 2026, célibataire ; les impôts cantonaux et communaux s'y ajoutent. Le taux de 6,8 % s'applique à la part obligatoire ; la part surobligatoire est souvent convertie à des taux inférieurs (env. 5,0–5,8 %) – votre rente effective figure dans l'état de prévoyance.</p>
<p><strong>Différences cantonales :</strong> Les cantons et communes lèvent leur propre impôt – certains avec des taux réduits spéciaux (p. ex. Bâle-Ville : 3 à 8 % par tranche), d'autres comme fraction du tarif ordinaire. La charge varie fortement selon le domicile : calculez votre total personnel avec le <a href="bezugsrechner.html">calculateur d'impôt sur les prestations en capital</a>.</p>
<p><strong>Conseil pratique :</strong> L'impôt unique sur le capital est faible (effectif fédéral env. 0,5 à 2 %). Mais : la rente coule à vie et comprend aussi la protection des survivants – le capital est épuisé ou investi et est alors soumis à l'impôt sur la fortune. L'impôt ne décide pas seul.</p>"""),

("Échelonnement : le levier – et le piège de l'addition",
 """<p>Le tarif d'un cinquième est <strong>progressif</strong> : une grande année unique coûte proportionnellement plus que plusieurs petits retraits étalés sur plusieurs années. Pour le 2e pilier, le levier est limité – la prestation en capital échoit à la retraite essentiellement en une année. Mais vous pouvez influencer le calendrier :</p>
<ul>
<li><strong>Retraite partielle :</strong> Beaucoup de règlements autorisent une retraite graduée – le capital est alors versé en plusieurs étapes (souvent jusqu'à trois) autour de la date de retraite, réparties sur plusieurs années fiscales.</li>
<li><strong>Coordonner le pilier 3a :</strong> Les avoirs 3a peuvent être répartis sur plusieurs comptes et années (voir <a href="saeule-3a-bezug-staffeln.html">retrait du pilier 3a : échelonné</a>). Attention au piège :</li>
</ul>
<p><strong>Le piège de l'addition :</strong> Si vous recevez dans la <strong>même année fiscale</strong> des prestations en capital du 2e pilier et du pilier 3a, beaucoup de cantons les <strong>additionnent</strong> pour le tarif spécial – Zurich (« additionnées et saisies globalement avec un seul impôt annuel »), Lucerne, Bâle-Ville et autres. Le montant additionné glisse dans des tranches de tarif supérieures. Planifiez : répartissez le capital de la caisse et les retraits 3a sur des années différentes.</p>
<p><strong>Conseil pratique :</strong> Le premier retrait partiel d'un compte 3a solde tout le compte (circulaire ESTV n° 18a) – celui qui veut échelonner doit avoir ouvert plusieurs comptes 3a à temps.</p>"""),

("Quatre erreurs typiques dans la comparaison rente vs. capital",
 """<ul>
<li><strong>Erreur 1 – comparer le net au brut :</strong> L'impôt sur le capital est unique et léger ; l'impôt sur la rente coule chaque année à votre taux marginal. Mais : la rente verse davantage au total sur une vie. Aucune n'est « meilleure » sans votre propre calcul.</li>
<li><strong>Erreur 2 – oublier la protection des survivants :</strong> L'indemnité en capital solde toutes les prétentions envers la caisse pour cette part – y compris la protection des survivants. Après le décès, la rente continue d'être versée au conjoint et aux enfants (rentes minimales légales).</li>
<li><strong>Erreur 3 – ignorer l'imposition ultérieure :</strong> Le capital retiré devient un bien privé : il est soumis à l'<strong>impôt sur la fortune</strong>, et les revenus qu'il génère à l'impôt sur le revenu (les gains en capital restent exonérés pour les biens privés). La rente elle-même n'est pas imposable à la fortune.</li>
<li><strong>Erreur 4 – rater les délais et l'addition :</strong> Le délai d'annonce pour l'option capital est souvent irrévocable ; les retraits de la caisse et du 3a dans la même année sont additionnés. Planifiez les deux à l'avance.</li>
</ul>"""),

("EP27 : l'augmentation est écartée – pour l'instant",
 """<p>Avec le <strong>paquet de décharges 2027 (EP27)</strong>, le Conseil fédéral avait prévu une imposition plus progressive des retraits en capital du 2e pilier et du pilier 3a – des tarifs nettement plus élevés pour les gros retraits unique. Le Conseil des États a rejeté la mesure dans la session d'hiver 2025 ; en mars 2026, elle n'a pas trouvé de majorité au Conseil national non plus. La loi du 20 mars 2026 sur le paquet de décharges 2027 est entrée en force sans référendum – <strong>sans</strong> modifier l'imposition des prestations en capital.</p>
<p>L'imposition séparée au tarif réduit d'un cinquième continue de s'appliquer. Celui qui planifie un gros retrait devrait vérifier la situation politique actuelle avant de décider – une nouvelle proposition peut être lancée à tout moment.</p>"""),

("En bref",
 """<ul>
<li><strong>Rente :</strong> imposable à 100 % comme revenu (art. 22 al. 1 LIFD), progressive à votre taux, à vie plus protection des survivants.</li>
<li><strong>Capital :</strong> imposé séparément au cinquième du tarif (art. 38 LIFD), unique, sans déductions sociales ; droit légal : un quart (art. 37 al. 2 LPP), le règlement autorise souvent plus.</li>
<li><strong>Conversion :</strong> taux de conversion minimum 6,8 % (art. 14 al. 2 LPP) – CHF 400'000 ≈ CHF 27'200/an.</li>
<li><strong>Échelonnement :</strong> les retraits caisse + 3a de la même année sont additionnés dans beaucoup de cantons – répartir sur plusieurs années.</li>
<li><strong>EP27 :</strong> augmentation prévue rejetée ; le tarif réduit continue.</li>
</ul>
<p><strong>Calculer maintenant :</strong> <a href="bezugsrechner.html">calculateur d'impôt sur les prestations en capital</a> (fédéral + cantonal, avec comparaison échelonnée) · <a href="3a-rechner.html">calculateur 3a</a> · ou faites vérifier votre décision de retraite par un professionnel vérifié : <a href="kontakt.html">demander un conseil</a>.</p>"""),
]

# ============================ ITALIANO ============================
IT = [
("Rendita o capitale: due logiche fiscali diverse",
 """<p>Alla pensione, la cassa di pensione non decide solo la forma del pagamento – si decide anche l'imposta. Una <strong>rendita di vecchiaia</strong> della previdenza professionale costituisce un <strong>reddito imponibile al 100 %</strong> (art. 22 cpv. 1 LIFD) – esattamente come la rendita AVS. Essa è soggetta alla sua aliquota marginale progressiva, tassata insieme ad altri redditi (interessi, affitti, eventualmente la rendita del partner) e cresce con ogni anno della sua vita.</p>
<p>Un <strong>prelievo in capitale</strong> segue regole diverse: le prestazioni in capitale della previdenza sono <strong>tassate separatamente</strong> (art. 38 cpv. 1 LIFD), sempre soggette a un'imposta annua piena, fissata per l'anno fiscale in cui maturano (cpv. 1bis). L'imposta è calcolata <strong>a un quinto delle tariffe</strong> secondo l'articolo 36 (cpv. 2); le deduzioni sociali <strong>non</strong> sono concedute (cpv. 3). Il pagamento non conta come reddito ordinario e non lo spinge in una progressione superiore. Per i contribuenti residenti in Svizzera non c'è ritenuta alla fonte: la cassa dichiara la prestazione (art. 129 LIFD) e lei riceve una verifica fiscale separata.</p>
<p><strong>Suggerimento pratico:</strong> L'imposta ridotta sul capitale è solo un fattore. Ciò che decide l'intero confronto è ciò che lei rinuncia in rendita vitalizia e in protezione dei superstiti. Il calcolatore d'imposta sulle prestazioni in capitale mostra i suoi numeri.</p>"""),

("Quanto capitale può esigere – il diritto al quarto e i regolamenti",
 """<p>Il legislatore prevede la rendita come caso normale: le prestazioni di vecchiaia, dei superstiti e d'invalidità sono «in regola erogate sotto forma di rendita» (art. 37 cpv. 1 LPP). Lei dispone comunque di margine di manovra:</p>
<ul>
<li><strong>Un quarto come diritto legale:</strong> La persona assicurata può esigere che <strong>un quarto del suo avere di vecchiaia</strong> le sia erogato come indennità in capitale unica (art. 37 cpv. 2 LPP) – senza che il regolamento debba prevedere nulla.</li>
<li><strong>Il regolamento può permettere di più:</strong> Molte casse di pensione prevedono nel regolamento la scelta tra rendita e capitale – fino al <strong>100 %</strong> dell'avere di vecchiaia (art. 37 cpv. 4 lett. a LPP). Altre limitano la quota (tipicamente 25 %). Il suo regolamento di previdenza è determinante.</li>
<li><strong>Piccoli avere:</strong> Se la rendita scende sotto il <strong>10 % della rendita AVS completa minima</strong>, la cassa può erogare un'indennità in capitale invece della rendita (art. 37 cpv. 3 LPP).</li>
</ul>
<p><strong>Due scadenze da notare:</strong> Il regolamento fissa un termine per far valere l'opzione capitale (art. 37 cpv. 4 lett. b LPP) – in pratica spesso diversi mesi prima della pensione, per iscritto e generalmente irrevocabile. E: le persone sposate o coloro che vivono in una partnership registrata necessitano del <strong>consenso scritto del coniuge</strong> per l'indennità in capitale (art. 37a LPP); in caso di rifiuto, il tribunale civile può essere adito.</p>"""),

("Il calcolo: l'imposta federale sul prelievo in capitale",
 """<p>L'imposta federale su un prelievo in capitale si calcola in due passaggi: lei determina la <strong>tariffa ordinaria</strong> applicabile all'importo prelevato secondo la tabella ESTV 2026 (tariffa base, o tariffa per coniugi) – e ne prende <strong>un quinto</strong> (art. 38 cpv. 2 LIFD). Esempio con un avere di cassa di pensione di <strong>CHF 400'000</strong> (federale, single):</p>
<table><thead><tr><th>Variante</th><th>Base di calcolo</th><th>Imposta federale / rendita</th></tr></thead><tbody>
<tr><td><strong>Rendita</strong> (intera)</td><td>CHF 400'000 × 6,8 % (tasso di conversione minimo, parte obbligatoria)</td><td>CHF 27'200 per anno – imponibile al 100 % come reddito</td></tr>
<tr><td><strong>Capitale</strong> – minimo legale (25 %)</td><td>CHF 100'000 → tariffa CHF 2'684,35</td><td><strong>CHF 536,87</strong> unica (0,54 %) ; i CHF 300'000 restanti come rendita CHF 20'400/anno</td></tr>
<tr><td><strong>Capitale</strong> – prelievo totale (se il regolamento lo permette)</td><td>CHF 400'000 → tariffa CHF 39'303</td><td><strong>CHF 7'860,60</strong> unica (1,97 %)</td></tr>
</tbody></table>
<p class="muted">Ipotesi: tariffa ESTV 2026, single; le imposte cantonali e comunali si aggiungono. Il tasso del 6,8 % si applica alla parte obbligatoria; la parte sovraobbligatoria è spesso convertita a tassi inferiori (circa 5,0–5,8 %) – la sua rendita effettiva figura nell'estratto previdenziale.</p>
<p><strong>Differenze cantonali:</strong> Cantoni e comuni levano la loro imposta – alcuni con aliquote ridotte speciali (per es. Basilea-Città: 3–8 % per tranche), altri come frazione della tariffa ordinaria. Il carico varia fortemente secondo il domicilio: calcoli il suo totale personale con il <a href="bezugsrechner.html">calcolatore d'imposta sulle prestazioni in capitale</a>.</p>
<p><strong>Suggerimento pratico:</strong> L'imposta unica sul capitale è bassa (effettiva federale circa 0,5–2 %). Ma: la rendita scorre in vita e comprende anche la protezione dei superstiti – il capitale è consumato o investito ed è quindi soggetto all'imposta sulla fortuna. L'imposta non decide da sola.</p>"""),

("Scaglionatura: la leva – e la trappola dell'addizionamento",
 """<p>La tariffa a un quinto è <strong>progressiva</strong>: un grande anno unico costa proporzionalmente di più di più piccoli prelievi distribuiti su più anni. Per il 2° pilastro la leva è limitata – la prestazione in capitale matura alla pensione essenzialmente in un anno. Ma lei può influenzare il tempismo:</p>
<ul>
<li><strong>Pensione parziale:</strong> Molti regolamenti permettono una pensione graduale – il capitale è quindi erogato in più passaggi (spesso fino a tre) attorno alla data di pensione, distribuito su più anni fiscali.</li>
<li><strong>Coordinare il pilastro 3a:</strong> Gli avere 3a possono essere distribuiti su più conti e anni (vedere <a href="saeule-3a-bezug-staffeln.html">prelievo pilastro 3a: scaglionato</a>). Attenzione alla trappola:</li>
</ul>
<p><strong>La trappola dell'addizionamento:</strong> Se lei riceve nello <strong>stesso anno fiscale</strong> prestazioni in capitale del 2° pilastro e del pilastro 3a, molti cantoni le <strong>addizionano</strong> per la tariffa speciale – Zurigo («addizionate e rilevate globalmente con un'unica imposta annua»), Losanna, Basilea-Città e altri. L'importo addizionato scivola in scaglioni di tariffa superiori. Planifichi: distribuisca il capitale della cassa e i prelievi 3a su anni diversi.</p>
<p><strong>Suggerimento pratico:</strong> Il primo prelievo parziale di un conto 3a salda l'intero conto (circolare ESTV n. 18a) – chi vuole scaglionare deve avere aperto in tempo più conti 3a.</p>"""),

("Quattro errori tipici nel confronto rendita vs. capitale",
 """<ul>
<li><strong>Errore 1 – confrontare il netto con il lordo:</strong> L'imposta sul capitale è unica e leggera; l'imposta sulla rendita scorre ogni anno alla sua aliquota marginale. Ma: la rendita eroga di più in totale su una vita. Nessuna delle due è «migliore» senza il proprio calcolo.</li>
<li><strong>Errore 2 – dimenticare la protezione dei superstiti:</strong> L'indennità in capitale salda tutte le pretese verso la cassa per questa parte – inclusa la protezione dei superstiti. Dopo il decesso, la rendita continua a essere versata al coniuge e ai figli (rendite minime legali).</li>
<li><strong>Errore 3 – ignorare la tassazione successiva:</strong> Il capitale prelevato diventa patrimonio privato: è soggetto all'<strong>imposta sulla fortuna</strong>, e i redditi che genera all'imposta sul reddito (le plusvalenze restano esenti per il patrimonio privato). La rendita stessa non è imponibile sulla fortuna.</li>
<li><strong>Errore 4 – mancare le scadenze e l'addizionamento:</strong> Il termine di annuncio per l'opzione capitale è spesso irrevocabile; i prelievi della cassa e del 3a nello stesso anno sono addizionati. Planifichi entrambi in anticipo.</li>
</ul>"""),

("EP27: l'aumento è messo da parte – per il momento",
 """<p>Con il <strong>pacchetto di sgombero 2027 (EP27)</strong>, il Consiglio federale aveva previsto una tassazione più progressiva dei prelievi in capitale del 2° pilastro e del pilastro 3a – tariffe nettamente più alte per grandi prelievi unici. Il Consiglio degli Stati ha rifiutato la misura nella sessione invernale 2025; in marzo 2026 non ha trovato una maggioranza neppure nel Consiglio nazionale. La legge del 20 marzo 2026 sul pacchetto di sgombero 2027 è entrata in vigore senza referendum – <strong>senza</strong> modificare la tassazione delle prestazioni in capitale.</p>
<p>La tassazione separata alla tariffa ridotta a un quinto continua a valere. Chi pianifica un grande prelievo dovrebbe verificare la situazione politica attuale prima di decidere – una nuova proposta può essere lanciata in qualsiasi momento.</p>"""),

("In breve",
 """<ul>
<li><strong>Rendita:</strong> imponibile al 100 % come reddito (art. 22 cpv. 1 LIFD), progressiva alla sua aliquota, in vita più protezione dei superstiti.</li>
<li><strong>Capitale:</strong> tassato separatamente a un quinto della tariffa (art. 38 LIFD), unica, senza deduzioni sociali; diritto legale: un quarto (art. 37 cpv. 2 LPP), il regolamento permette spesso di più.</li>
<li><strong>Conversione:</strong> tasso di conversione minimo 6,8 % (art. 14 cpv. 2 LPP) – CHF 400'000 ≈ CHF 27'200/anno.</li>
<li><strong>Scaglionatura:</strong> i prelievi della cassa e del 3a dello stesso anno sono addizionati in molti cantoni – distribuire su più anni.</li>
<li><strong>EP27:</strong> aumento previsto rifiutato; la tariffa ridotta continua.</li>
</ul>
<p><strong>Calcoli adesso:</strong> <a href="bezugsrechner.html">calcolatore d'imposta sulle prestazioni in capitale</a> (federale + cantonale, con confronto scaglionato) · <a href="3a-rechner.html">calcolatore 3a</a> · oppure faccia esaminare la sua decisione di pensione da una persona qualificata verificata: <a href="kontakt.html">richiedere una consulenza</a>.</p>"""),
]

CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["saeule-3a-bezug-staffeln.html", "teilliquidation-pensionskasse-auszahlung.html", "pensionskassen-einkauf-steuern-sparen.html"]

os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
