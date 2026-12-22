#!/usr/bin/env python3
# Build quellensteuer-nachtraegliche-veranlagung (2026-12-22, picker pick).
# Facts verified: Art. 89/89a DBG + KS 45: mandatory NOV >= CHF 120'000
# gross employment income (per spouse); voluntary NOV by 31 Mar following
# year, forfeiture deadline, then automatic NOV until end of source-tax duty.
# Worked example via scripts/tax_engine.js calcGross (single, age 35,
# no children, standard deductions): ZH total CHF 18'647 (federal 3'474),
# LU 17'094, TI 22'506, BS 22'080, VD 25'370, GE 25'135.
import sys, os
REPO = "/Users/pino/Code/steuerberatung.ch"
sys.path.insert(0, os.path.join(REPO, "scripts"))
import article_template as at
SLUG = "quellensteuer-nachtraegliche-veranlagung"
U = [
 ("https://www.estv2.admin.ch/dvs/kreisschreiben/dbst-ks-2019-1-045-d-de.pdf", None),
 ("https://www.estv.admin.ch/dam/de/sd-web/a7vG5hlZeAdW/dbst-ks-2022-1-045-d-faq-de.pdf", None),
 ("https://www.fedlex.admin.ch/eli/cc/2011/441/de", None),
 ("https://www.zh.ch/de/steuern-finanzen/steuern/treuhaender/steuerbuch/steuerbuch-definition/zstb-26-2.html", None),
]
SRC = {
 "de": [(U[0][0],"ESTV: Kreisschreiben Nr. 45 (Quellenbesteuerung des Erwerbseinkommens)"),
        (U[1][0],"ESTV: Kreisschreiben Nr. 45 – Fragen und Antworten"),
        (U[2][0],"Fedlex: Bundesgesetz über die direkte Bundessteuer (DBG, SR 642) – Art. 89, 89a"),
        (U[3][0],"Kanton Zürich: ZStB Nr. 26-2 (Expatriates-Richtlinien)")],
 "en": [(U[0][0],"ESTV (Federal Tax Administration): Circular Letter No. 45 (source taxation of employment income)"),
        (U[1][0],"ESTV: Circular Letter No. 45 – questions and answers"),
        (U[2][0],"Fedlex: Federal Act on Direct Federal Tax (DBG, SR 642) – Art. 89, 89a"),
        (U[3][0],"Canton of Zurich: ZStB No. 26-2 (expatriates guidelines)")],
 "fr": [(U[0][0],"AFC : Circulaire no 45 (imposition à la source du revenu d’activité)"),
        (U[1][0],"AFC : Circulaire no 45 – questions et réponses"),
        (U[2][0],"Fedlex : Loi fédérale sur l’impôt direct fédéral (LIFD, RS 642) – art. 89, 89a"),
        (U[3][0],"Canton de Zurich : ZStB no 26-2 (directives expatriés)")],
 "it": [(U[0][0],"UFF : Circolare n. 45 (imposta alla fonte sul reddito da attività)"),
        (U[1][0],"UFF : Circolare n. 45 – domande e risposte"),
        (U[2][0],"Fedlex: Legge federale sull’imposta federale diretta (DIF, RS 642) – art. 89, 89a"),
        (U[3][0],"Cantone Zurigo: ZStB n. 26-2 (direttive expatriates)")],
}
TITLE = {
 "de": "Quellensteuer oder ordentliche Veranlagung: Lohnt sich der Antrag?",
 "en": "Source tax or regular assessment: is applying worthwhile?",
 "fr": "Impôt à la source ou taxation ordinaire : vaut-il la peine de demander ?",
 "it": "Imposta alla fonte o tassazione ordinaria: conviene presentare domanda?",
}
META = {
 "de": "NOV für B-/C-Ausländer: ab CHF 120'000 Pflicht, bis 31. März beantragbar. So holen Quellensteuerpflichtige zu viel bezahlte Steuern zurück – mit Rechenbeispiel pro Kanton.",
 "en": "Retrospective regular assessment for B/C permit holders: mandatory from CHF 120,000, applicable by 31 March. How source-tax payers reclaim overpaid tax – with a worked example by canton.",
 "fr": "Taxation ordinaire rétrospective pour titulaires B/C : obligatoire dès CHF 120'000, demande jusqu’au 31 mars. Comment récupérer l’impôt trop perçu – avec exemple chiffré par canton.",
 "it": "Tassazione ordinaria retrospettiva per titolari B/C: obbligatoria da CHF 120'000, domanda entro il 31 marzo. Come recuperare le imposte pagate in eccesso – con esempio numerico per cantone.",
}

DE = [
("Wer Quellensteuer zahlt – und wer nicht",
 "<p>Wer mit einer <strong>B- oder C-Bewilligung</strong> in der Schweiz arbeitet, wird in der Regel <strong>an der Quelle</strong> besteuert: Der Arbeitgeber zieht monatlich eine Quellensteuer auf den Lohn ab und führt sie ans Steueramt weiter. Eine eigene Steuererklärung gibt es dafür zunächst nicht – die Pauschalabzüge in den Quellensteuertarifen gelten grundsätzlich als abschliessend.</p>"
 "<p>Das bedeutet nicht, dass die Sache damit erledigt ist. Die <strong>nachträgliche ordentliche Veranlagung (NOV)</strong> ersetzt die Quellensteuer durch eine echte, individuelle Veranlagung: Alle Einkünfte und Vermögen werden deklariert, alle Abzüge – etwa für Berufskosten, Krankenkassenprämien, Säule 3a oder Unterhalt – werden effektiv berücksichtigt, und die bereits abgezogene Quellensteuer wird <strong>zinslos</strong> auf die festgesetzte Steuer angerechnet. Zu viel Gezahltes kommt zurück, zu wenig Gezahltes muss nachgezahlt werden.</p>"
 "<p><strong>Praxistipp:</strong> Prüfen Sie zuerst, ob Sie überhaupt quellensteuerpflichtig sind. Wer eine <strong>A-Bewilligung</strong> (Schweizer Bürgerrecht) hat, wird wie eine Schweizerin oder ein Schweizer ordentlich veranlagt – die Quellensteuer betrifft nur Ausländerinnen und Ausländer mit B- oder C-Bewilligung (sowie bestimmte Grenzgänger).</p>"),
("Pflicht ab CHF 120'000, sonst auf Antrag bis 31. März",
 "<p>Die NOV ist in zwei Fällen <strong>obligatorisch</strong> (Art. 89 DBG): Das Bruttoeinkommen aus unselbstständiger Erwerbstätigkeit erreicht <strong>CHF 120'000</strong> (pro Ehegatte bei Verheirateten) – oder die Person hat Einkünfte, die nicht der Quellensteuer unterliegen, etwa selbstständige Tätigkeit, Kapital- oder Vermögenserträge. Dann wird sie von Amtes wegen ordentlich veranlagt.</p>"
 "<p>Darunter bleibt die NOV <strong>freiwillig</strong>: Sie können sie bis zum <strong>31. März des Folgejahres</strong> beantragen (Art. 89a DBG). Diese Frist ist eine <strong>Verwirkungsfrist</strong> – sie lässt sich weder verlängern noch erstrecken. Wer zu spät anträgt, kann darauf nicht mehr eingetreten werden. Ein einmal gestellter Antrag gilt danach bis zum Ende der Quellensteuerpflicht: In den folgenden Jahren erhalten Sie die Formulare automatisch.</p>"
 "<p>Für <strong>quasi-Anässige</strong> – Wohnsitz im Ausland, mindestens 90&nbsp;% der Einkünfte aus der Schweiz – gilt eine eigene Regelung: Sie können die NOV jährlich bis 31. März beantragen (Expatriates-Verordnung). Auch hier zählt der 31. März.</p>"
 "<p><strong>Praxistipp:</strong> Merken Sie sich den 31. März wie einen Zahltag. Ein Antrag für das Vorjahr ist nach diesem Datum endgültig versperrt – auch wenn die Überzahlung offensichtlich ist.</p>"),
("Rechenbeispiel: Was die NOV in Zürich konkret bringt",
 "<p>Eine ledige, 35-jährige Angestellte in Zürich verdient <strong>CHF 130'000 Bruttolohn</strong> pro Jahr und hat keine Kinder. Die ordentliche Veranlagung mit den Standardabzügen des <a href=\"rechner.html\">Steuerrechners</a> (AHV/IV/EO, ALV, NBU, BVG, Berufskosten, Krankenkassenprämien) ergibt:</p>"
 "<table><thead><tr><th>Komponente</th><th>Betrag</th></tr></thead><tbody>"
 "<tr><td>Direkte Bundessteuer</td><td>CHF 3'474</td></tr><tr><td>Kanton Zürich</td><td>CHF 6'725</td></tr>"
 "<tr><td>Gemeinde</td><td>CHF 8'424</td></tr><tr><td>Personensteuer</td><td>CHF 24</td></tr>"
 "<tr><td><strong>Gesamt (ordentliche Veranlagung)</strong></td><td><strong>CHF 18'647</strong></tr></tbody></table>"
 "<p>Hat der Arbeitgeber im Jahr <strong>CHF 21'000 Quellensteuer</strong> abgezogen (beispielhafte Tarifwirkung mit Pauschalabzügen), ergibt die NOV eine <strong>Rückerstattung von CHF 2'353</strong> (21'000 − 18'647) – zinslos, ohne Zinsen und ohne Zinsverlust. Der eigentliche Gewinn entsteht aber erst durch die <strong>effektiven Abzüge</strong>: Eine Säule-3a-Einzahlung von bis zu <strong>CHF 7'258</strong> (Maximum 2026 für Angestellte mit BVG) senkt das zu versteuernde Einkommen zusätzlich – prüfen Sie das mit dem <a href=\"3a-rechner.html\">3a-Rechner</a>. Werden umgekehrt höhere Steuern festgesetzt, ist die Differenz nachzuzahlen.</p>"
 "<div class=\"cta-mid\"><strong>Rechnen Sie Ihren Fall vor dem 31. März durch:</strong> Mit dem <a href=\"rechner.html\">Steuerrechner</a> sehen Sie in einer Minute, was die ordentliche Veranlagung in Ihrer Gemeinde kosten würde. Ob sich die NOV für Sie lohnt, hängt von Abzügen und Nebeneinkünften ab – eine <a href=\"partner-pruefung.html\">geprüfte Fachperson</a> prüft den Antrag: <a href=\"kontakt.html\">Offerte anfragen</a>.</div>"),
("Die Unterschiede nach Kanton: gleicher Lohn, sehr verschiedene Steuern",
 "<p>Die Quellensteuer folgt kantonalen Tarifen – deshalb variiert der Nutzen der NOV stark nach Wohnkanton. Für die gleiche Person (ledig, 35, CHF 130'000 Bruttolohn, keine Kinder, Standardabzüge) ergibt der Steuerrechner:</p>"
 "<table><thead><tr><th>Kanton</th><th>Ordentliche Steuer gesamt</th></tr></thead><tbody>"
 "<tr><td>LU</td><td>CHF 17'094</td></tr><tr><td>ZH</td><td>CHF 18'647</td></tr><tr><td>BS</td><td>CHF 22'080</td></tr>"
 "<tr><td>TI</td><td>CHF 22'506</td></tr><tr><td>GE</td><td>CHF 25'135</td></tr><tr><td>VD</td><td>CHF 25'370</td></tr></tbody></table>"
 "<p>Die Spanne beträgt über <strong>CHF 8'000</strong> beim identischen Lohn. In Kantonen mit hohen Tarifen (VD, GE) ist die Pauschalwirkung der Quellensteuer besonders spürbar – und die NOV mit effektiven Abzügen oft besonders lohnend. Umgekehrt kann die NOV in einem günstigen Kanton mit wenigen Abzügen auch zu einer Nachzahlung führen; der Antrag ist eine <strong>Entscheidung, keine Garantie</strong>.</p>"
 "<p><strong>Praxistipp:</strong> Vergleichen Sie nicht nur die Steuer, sondern auch, ob Sie <strong>anderes Vermögen oder Einkommen</strong> haben (Depot, Mieteinnahmen, zweite Erwerbstätigkeit). Solche Einkünfte machen die NOV in der Regel ohnehin obligatorisch – und gehören dann vollständig deklariert.</p>"),
("Wann die NOV sich lohnt – und wann nicht",
 "<ul><li><strong>Ja, wenn:</strong> Sie Säule 3a einzahlen, hohe Krankenkassenprämien, Unterhaltskosten oder Berufskosten haben, Kinder oder eine duale Erwerbstätigkeit geltend machen können – oder Vermögen und Nebeneinkünfte deklarieren müssen.</li>"
 "<li><strong>Vorsicht, wenn:</strong> Sie kaum Abzüge geltend machen können und Ihr Lohn nahe am Tarif liegt. Dann kann die individuelle Veranlagung teurer sein als die Pauschale – die Nachzahlung ist aber in der Regel moderat.</li>"
 "<li><strong>Nein, wenn:</strong> Sie bereits ordentlich veranlagt sind (A-Bewilligung) oder die Frist des 31. März für das betreffende Jahr bereits abgelaufen ist.</li></ul>"
 "<p>Verwechseln Sie die NOV nicht mit der <strong>Neuberechnung der Quellensteuer</strong>: War der Bruttolohn, das satzbestimmende Einkommen oder der Tarif falsch, kann bis 31. März eine Neuberechnung beantragt werden – das ist ein Fehlerkorrektur-Verfahren ohne volle Steuererklärung und ersetzt die NOV nicht.</p>"
 "<p><strong>Nächste Schritte:</strong> Rechnen Sie Ihren Lohn mit dem <a href=\"rechner.html\">Steuerrechner</a>, listen Sie alle effektiven Abzüge auf und beantragen Sie die NOV bis <strong>31. März</strong> beim Steueramt Ihres Wohnsitzkantons. Hilfreiche Grundlagen: <a href=\"quellensteuer-nov-zusatzabzuege.html\">Zusatzabzüge nachholen</a> und <a href=\"expats-steuern-schweiz.html\">Steuern für Expats</a>.</p>"),
]
EN = [
("Who pays source tax – and who does not",
 "<p>People working in Switzerland with a <strong>B or C permit</strong> are usually taxed <strong>at source</strong>: the employer withholds source tax monthly on the salary and remits it to the tax authority. There is initially no separate tax return – the flat-rate deductions in the source-tax tariffs are generally final.</p>"
 "<p>That does not mean the matter is closed. The <strong>retrospective regular assessment (NOV)</strong> replaces source tax with a genuine individual assessment: all income and assets are declared, all deductions – for professional expenses, health insurance premiums, pillar 3a or maintenance – are taken into account on an actual basis, and the source tax already withheld is credited <strong>interest-free</strong> against the assessed tax. Overpaid amounts come back; underpaid amounts must be topped up.</p>"
 "<p><strong>Practical tip:</strong> First check whether you are subject to source tax at all. Anyone with an <strong>A permit</strong> (Swiss citizenship) is assessed regularly like a Swiss national – source tax affects only foreigners with a B or C permit (and certain cross-border commuters).</p>"),
("Mandatory from CHF 120,000, otherwise apply by 31 March",
 "<p>The NOV is <strong>mandatory</strong> in two cases (Art. 89 DTA): gross employment income reaches <strong>CHF 120,000</strong> (per spouse for married couples) – or the person has income not subject to source tax, such as self-employment, capital or asset income. The person is then assessed regularly ex officio.</p>"
 "<p>Below that threshold the NOV is <strong>voluntary</strong>: you can apply for it by <strong>31 March of the following year</strong> (Art. 89a DTA). This deadline is a <strong>forfeiture deadline</strong> – it can neither be extended nor postponed. A late application cannot be entertained. Once applied for, it applies until the end of your source-tax liability: in subsequent years you receive the forms automatically.</p>"
 "<p>For <strong>quasi-residents</strong> – residence abroad, at least 90% of income from Switzerland – a separate regime applies: they may apply for the NOV annually by 31 March (Expatriates Ordinance). Here too, 31 March counts.</p>"
 "<p><strong>Practical tip:</strong> Treat 31 March like a pay day. An application for the previous year is definitively barred after that date – even if the overpayment is obvious.</p>"),
("Worked example: what the NOV concretely delivers in Zurich",
 "<p>A single, 35-year-old employee in Zurich earns <strong>CHF 130,000 gross salary</strong> per year and has no children. The regular assessment with the standard deductions of the <a href=\"rechner.html\">tax calculator</a> (AHV/IV/EO, unemployment insurance, NBU, occupational pension, professional expenses, health insurance premiums) yields:</p>"
 "<table><thead><tr><th>Component</th><th>Amount</th></tr></thead><tbody>"
 "<tr><td>Federal direct tax</td><td>CHF 3,474</td></tr><tr><td>Canton of Zurich</td><td>CHF 6,725</td></tr>"
 "<tr><td>Municipality</td><td>CHF 8,424</td></tr><tr><td>Personnel tax</td><td>CHF 24</td></tr>"
 "<tr><td><strong>Total (regular assessment)</strong></td><td><strong>CHF 18,647</strong></tr></tbody></table>"
 "<p>If the employer withheld <strong>CHF 21,000 in source tax</strong> during the year (illustrative tariff effect with flat-rate deductions), the NOV produces a <strong>refund of CHF 2,353</strong> (21,000 − 18,647) – interest-free. The real gain, however, comes from the <strong>actual deductions</strong>: a pillar 3a contribution of up to <strong>CHF 7,258</strong> (2026 maximum for employees with an occupational pension scheme) further reduces taxable income – check it with the <a href=\"3a-rechner.html\">pillar 3a calculator</a>. If higher taxes are assessed instead, the difference must be paid.</p>"
 "<div class=\"cta-mid\"><strong>Run your case before 31 March:</strong> With the <a href=\"rechner.html\">tax calculator</a> you see in one minute what a regular assessment would cost in your municipality. Whether the NOV pays off for you depends on deductions and side income – a <a href=\"partner-pruefung.html\">vetted professional</a> can check the application: <a href=\"kontakt.html\">request a quote</a>.</div>"),
("Differences by canton: same salary, very different taxes",
 "<p>Source tax follows cantonal tariffs – so the benefit of the NOV varies greatly by canton of residence. For the same person (single, 35, CHF 130,000 gross salary, no children, standard deductions), the tax calculator yields:</p>"
 "<table><thead><tr><th>Canton</th><th>Regular tax total</th></tr></thead><tbody>"
 "<tr><td>LU</td><td>CHF 17,094</td></tr><tr><td>ZH</td><td>CHF 18,647</td></tr><tr><td>BS</td><td>CHF 22,080</td></tr>"
 "<tr><td>TI</td><td>CHF 22,506</td></tr><tr><td>GE</td><td>CHF 25,135</td></tr><tr><td>VD</td><td>CHF 25,370</td></tr></tbody></table>"
 "<p>The spread exceeds <strong>CHF 8,000</strong> at identical salary. In high-tariff cantons (VD, GE) the flat-rate effect of source tax is particularly noticeable – and the NOV with actual deductions often particularly worthwhile. Conversely, in a low-tax canton with few deductions, the NOV can also lead to a top-up payment; the application is a <strong>decision, not a guarantee</strong>.</p>"
 "<p><strong>Practical tip:</strong> Compare not only the tax, but also whether you have <strong>other assets or income</strong> (brokerage account, rental income, second employment). Such income normally makes the NOV mandatory anyway – and must then be declared in full.</p>"),
("When the NOV pays off – and when it does not",
 "<ul><li><strong>Yes, if:</strong> you contribute to pillar 3a, have high health insurance premiums, maintenance costs or professional expenses, can claim children or dual employment – or must declare assets and side income.</li>"
 "<li><strong>Caution, if:</strong> you can claim few deductions and your salary is close to the tariff. Then an individual assessment can be more expensive than the flat rate – though the top-up is usually moderate.</li>"
 "<li><strong>No, if:</strong> you are already assessed regularly (A permit) or the 31 March deadline for the relevant year has already passed.</li></ul>"
 "<p>Do not confuse the NOV with a <strong>recalculation of source tax</strong>: if the gross salary, the rate-determining income or the tariff was wrong, a recalculation can be requested by 31 March – that is an error-correction procedure without a full tax return and does not replace the NOV.</p>"
 "<p><strong>Next steps:</strong> Run your salary through the <a href=\"rechner.html\">tax calculator</a>, list all actual deductions and apply for the NOV by <strong>31 March</strong> at the tax office of your canton of residence. Helpful background: <a href=\"quellensteuer-nov-zusatzabzuege.html\">claiming additional deductions</a> and <a href=\"expats-steuern-schweiz.html\">taxes for expats</a>.</p>"),
]
FR = [
("Qui paie l’impôt à la source – et qui ne le paie pas",
 "<p>Les personnes qui travaillent en Suisse avec un permis <strong>B ou C</strong> sont en règle générale imposées <strong>à la source</strong> : l’employeur retient mensuellement un impôt à la source sur le salaire et le reverse au service fiscal. Il n’y a d’abord pas de déclaration d’impôt distincte – les déductions forfaitaires des barèmes d’impôt à la source sont en principe définitives.</p>"
 "<p>Cela ne signifie pas que le dossier est clos. La <strong>taxation ordinaire rétrospective (TOR)</strong> remplace l’impôt à la source par une taxation individuelle réelle : tous les revenus et patrimoines sont déclarés, toutes les déductions – frais professionnels, primes d’assurance-maladie, pilier 3a ou pensions alimentaires – sont prises en compte sur la base réelle, et l’impôt à la source déjà retenu est imputé <strong>sans intérêts</strong> sur l’impôt établi. Les montants trop perçus sont remboursés, les montants insuffisants doivent être complétés.</p>"
 "<p><strong>Conseil pratique :</strong> vérifiez d’abord si vous êtes effectivement passible de l’impôt à la source. Toute personne titulaire d’un permis <strong>A</strong> (nationalité suisse) est taxée ordinairement comme un ressortissant suisse – l’impôt à la source ne concerne que les étrangers titulaires d’un permis B ou C (et certains frontaliers).</p>"),
("Obligatoire dès CHF 120'000, sinon demande jusqu’au 31 mars",
 "<p>La TOR est <strong>obligatoire</strong> dans deux cas (art. 89 LIFD) : le revenu brut d’activité salariée atteint <strong>CHF 120'000</strong> (par conjoint pour les couples mariés) – ou la personne dispose de revenus non passibles de l’impôt à la source, comme une activité indépendante, des revenus du capital ou du patrimoine. Elle est alors taxée d’office.</p>"
 "<p>En dessous de ce seuil, la TOR est <strong>facultative</strong> : vous pouvez en faire la demande jusqu’au <strong>31 mars de l’année suivante</strong> (art. 89a LIFD). Ce délai est un <strong>délai de déchéance</strong> – il ne peut être ni prolongé ni reporté. Une demande tardive ne peut pas être traitée. Une fois demandée, elle vaut jusqu’à la fin de l’obligation d’imposition à la source : les années suivantes, vous recevez les formulaires automatiquement.</p>"
 "<p>Pour les <strong>quasi-résidents</strong> – domicile à l’étranger, au moins 90&nbsp;% des revenus provenant de Suisse – un régime distinct s’applique : ils peuvent demander la TOR chaque année jusqu’au 31 mars (ordonnance sur les expatriés). Ici aussi, c’est le 31 mars qui compte.</p>"
 "<p><strong>Conseil pratique :</strong> traitez le 31 mars comme un jour de paie. Une demande pour l’année précédente est définitivement barrée après cette date – même si le trop-perçu est évident.</p>"),
("Exemple chiffré : ce que la TOR apporte concrètement à Zurich",
 "<p>Une employée célibataire de 35 ans à Zurich gagne <strong>CHF 130'000 de salaire brut</strong> par année et n’a pas d’enfant. La taxation ordinaire avec les déductions standard du <a href=\"rechner.html\">calculateur fiscal</a> (AVS/AI/APG, assurance-chômage, AC, prévoyance professionnelle, frais professionnels, primes d’assurance-maladie) donne :</p>"
 "<table><thead><tr><th>Composante</th><th>Montant</th></tr></thead><tbody>"
 "<tr><td>Impôt fédéral direct</td><td>CHF 3'474</td></tr><tr><td>Canton de Zurich</td><td>CHF 6'725</td></tr>"
 "<tr><td>Commune</td><td>CHF 8'424</td></tr><tr><td>Impôt personnel</td><td>CHF 24</td></tr>"
 "<tr><td><strong>Total (taxation ordinaire)</strong></td><td><strong>CHF 18'647</strong></tr></tbody></table>"
 "<p>Si l’employeur a retenu <strong>CHF 21'000 d’impôt à la source</strong> pendant l’année (effet de barème illustratif avec déductions forfaitaires), la TOR produit un <strong>remboursement de CHF 2'353</strong> (21'000 − 18'647) – sans intérêts. Le vrai gain vient cependant des <strong>déductions réelles</strong> : un versement au pilier 3a jusqu’à <strong>CHF 7'258</strong> (maximum 2026 pour les employés avec caisse de pension) réduit encore le revenu imposable – vérifiez-le avec le <a href=\"3a-rechner.html\">calculateur pilier 3a</a>. Si l’impôt établi est en revanche plus élevé, la différence doit être acquittée.</p>"
 "<div class=\"cta-mid\"><strong>Faites vos calculs avant le 31 mars :</strong> avec le <a href=\"rechner.html\">calculateur fiscal</a>, vous voyez en une minute ce que coûterait une taxation ordinaire dans votre commune. Que la TOR en vaille la peine dépend de vos déductions et revenus accessoires – un <a href=\"partner-pruefung.html\">spécialiste vérifié</a> peut examiner la demande : <a href=\"kontakt.html\">demander un devis</a>.</div>"),
("Les différences selon le canton : même salaire, impôts très différents",
 "<p>L’impôt à la source suit les barèmes cantonaux – l’avantage de la TOR varie donc fortement selon le canton de domicile. Pour la même personne (célibataire, 35 ans, CHF 130'000 de salaire brut, pas d’enfant, déductions standard), le calculateur fiscal donne :</p>"
 "<table><thead><tr><th>Canton</th><th>Impôt ordinaire total</th></tr></thead><tbody>"
 "<tr><td>LU</td><td>CHF 17'094</td></tr><tr><td>ZH</td><td>CHF 18'647</td></tr><tr><td>BS</td><td>CHF 22'080</td></tr>"
 "<tr><td>TI</td><td>CHF 22'506</td></tr><tr><td>GE</td><td>CHF 25'135</td></tr><tr><td>VD</td><td>CHF 25'370</td></tr></tbody></table>"
 "<p>L’écart dépasse <strong>CHF 8'000</strong> à salaire identique. Dans les cantons à barèmes élevés (VD, GE), l’effet forfaitaire de l’impôt à la source est particulièrement marqué – et la TOR avec déductions réelles souvent particulièrement avantageuse. Inversement, dans un canton favorable avec peu de déductions, la TOR peut aussi entraîner un complément ; la demande est une <strong>décision, pas une garantie</strong>.</p>"
 "<p><strong>Conseil pratique :</strong> comparez non seulement l’impôt, mais aussi si vous disposez d’<strong>autres patrimoines ou revenus</strong> (compte-titres, revenus locatifs, deuxième activité). De tels revenus rendent la TOR obligatoire de toute façon – et doivent alors être déclarés intégralement.</p>"),
("Quand la TOR vaut la peine – et quand elle ne vaut pas la peine",
 "<ul><li><strong>Oui, si :</strong> vous versez au pilier 3a, avez des primes d’assurance-maladie élevées, des frais professionnels ou alimentaires, pouvez faire valoir des enfants ou une double activité – ou devez déclarer un patrimoine et des revenus accessoires.</li>"
 "<li><strong>Attention, si :</strong> vous pouvez faire valoir peu de déductions et votre salaire se situe près du barème. Une taxation individuelle peut alors coûter plus cher que le forfait – le complément est toutefois en général modéré.</li>"
 "<li><strong>Non, si :</strong> vous êtes déjà taxé ordinairement (permis A) ou que le délai du 31 mars pour l’année concernée est déjà dépassé.</li></ul>"
 "<p>Ne confondez pas la TOR avec le <strong>recalcul de l’impôt à la source</strong> : si le salaire brut, le revenu déterminant le taux ou le barème était erroné, un recalcul peut être demandé jusqu’au 31 mars – c’est une procédure de correction d’erreur sans déclaration complète et elle ne remplace pas la TOR.</p>"
 "<p><strong>Prochaines étapes :</strong> passez votre salaire dans le <a href=\"rechner.html\">calculateur fiscal</a>, dressez la liste de toutes vos déductions réelles et demandez la TOR d’ici au <strong>31 mars</strong> au service fiscal de votre canton de domicile. Bases utiles : <a href=\"quellensteuer-nov-zusatzabzuege.html\">récupérer des déductions supplémentaires</a> et <a href=\"expats-steuern-schweiz.html\">impôts pour les expatriés</a>.</p>"),
]
IT = [
("Chi paga l’imposta alla fonte – e chi non la paga",
 "<p>Chi lavora in Svizzera con un permesso <strong>B o C</strong> è in genere tassato <strong>alla fonte</strong>: il datore di lavoro trattiene mensilmente un’imposta alla fonte sullo stipendio e la versa all’uffico fiscale. Non c’è quindi inizialmente una dichiarazione separata – le deduzioni forfettarie dei tariffi d’imposta alla fonte valgono in linea di principio in via definitiva.</p>"
 "<p>Non significa che la faccenda sia chiusa. La <strong>tassazione ordinaria retrospettiva (TOR)</strong> sostituisce l’imposta alla fonte con una tassazione individuale reale: tutti i redditi e i patrimoni sono dichiarati, tutte le deduzioni – spese professionali, premi assicurazione malattie, pilastro 3a o alimenti – sono prese in considerazione in base effettiva e l’imposta alla fonte già trattenuta è imputata <strong>senza interessi</strong> sull’imposta stabilita. Gli importi pagati in eccesso vengono rimborsati, quelli pagati in difetto devono essere integrati.</p>"
 "<p><strong>Consiglio pratico:</strong> prima verificate se siete effettivamente soggetti a imposta alla fonte. Chi ha un permesso <strong>A</strong> (cittadinanza svizzera) è tassato ordinariamente come un cittadino svizzero – l’imposta alla fonte riguarda solo gli stranieri con permesso B o C (e alcuni frontalieri).</p>"),
("Obbligatoria da CHF 120'000, altrimenti domanda entro il 31 marzo",
 "<p>La TOR è <strong>obbligatoria</strong> in due casi (art. 89 DIF): il reddito lordo da attività dipendente raggiunge <strong>CHF 120'000</strong> (per coniuge nei casi di matrimonio) – o la persona ha redditi non soggetti a imposta alla fonte, come attività indipendente, redditi di capitale o patrimoniali. È allora tassata d’ufficio.</p>"
 "<p>Sotto questa soglia la TOR è <strong>facoltativa</strong>: può essere domandata entro il <strong>31 marzo dell’anno seguente</strong> (art. 89a DIF). Questo termine è un <strong>termine di decadenza</strong> – non può essere né prorogato né differito. Una domanda tardiva non può essere esaminata. Una volta presentata, la TOR vale fino alla fine dell’obbligo d’imposta alla fonte: negli anni successivi i moduli vengono inviati automaticamente.</p>"
 "<p>Per i <strong>quasi-residenti</strong> – residenza all’estero, almeno il 90&nbsp;% dei redditi dalla Svizzera – si applica una disciplina separata: possono domandare la TOR ogni anno entro il 31 marzo (ordinanza sugli expatriates). Anche qui conta il 31 marzo.</p>"
 "<p><strong>Consiglio pratico:</strong> considerate il 31 marzo come un giorno di paga. Una domanda per l’anno precedente è definitivamente preclusa dopo tale data – anche se il pagamento in eccesso è evidente.</p>"),
("Esempio numerico: cosa porta la TOR a Zurigo in concreto",
 "<p>Una dipendente single di 35 anni a Zurigo guadagna <strong>CHF 130'000 di stipendio lordo</strong> all’anno e non ha figli. La tassazione ordinaria con le deduzioni standard del <a href=\"rechner.html\">calcolatore fiscale</a> (AVS/AI/IPG, assicurazione disoccupazione, NBU, previdenza professionale, spese professionali, premi assicurazione malattie) dà:</p>"
 "<table><thead><tr><th>Componente</th><th>Importo</th></tr></thead><tbody>"
 "<tr><td>Imposta federale diretta</td><td>CHF 3'474</td></tr><tr><td>Cantone Zurigo</td><td>CHF 6'725</td></tr>"
 "<tr><td>Comune</td><td>CHF 8'424</td></tr><tr><td>Imposta personale</td><td>CHF 24</td></tr>"
 "<tr><td><strong>Totale (tassazione ordinaria)</strong></td><td><strong>CHF 18'647</strong></tr></tbody></table>"
 "<p>Se il datore di lavoro ha trattenuto <strong>CHF 21'000 di imposta alla fonte</strong> durante l’anno (effetto tariffario illustrativo con deduzioni forfettarie), la TOR produce un <strong>rimborso di CHF 2'353</strong> (21'000 − 18'647) – senza interessi. Il vero guadagno deriva però dalle <strong>deduzioni effettive</strong>: un versamento al pilastro 3a fino a <strong>CHF 7'258</strong> (massimo 2026 per dipendenti con cassa pensione) riduce ulteriormente il reddito imponibile – verificate con il <a href=\"3a-rechner.html\">calcolatore pilastro 3a</a>. Se invece l’imposta stabilita è più alta, la differenza va integrata.</p>"
 "<div class=\"cta-mid\"><strong>Calcolate il vostro caso prima del 31 marzo:</strong> con il <a href=\"rechner.html\">calcolatore fiscale</a> vedete in un minuto quanto costerebbe la tassazione ordinaria nel vostro comune. Se la TOR conviene dipende da deduzioni e redditi accessori – una <a href=\"partner-pruefung.html\">persona di fiducia verificata</a> può esaminare la domanda: <a href=\"kontakt.html\">richiedere un preventivo</a>.</div>"),
("Le differenze per cantone: stesso stipendio, imposte molto diverse",
 "<p>L’imposta alla fonte segue i tariffi cantonali – quindi il vantaggio della TOR varia molto a seconda del cantone di residenza. Per la stessa persona (single, 35 anni, CHF 130'000 di stipendio lordo, nessun figlio, deduzioni standard), il calcolatore fiscale dà:</p>"
 "<table><thead><tr><th>Cantone</th><th>Imposta ordinaria totale</th></tr></thead><tbody>"
 "<tr><td>LU</td><td>CHF 17'094</td></tr><tr><td>ZH</td><td>CHF 18'647</td></tr><tr><td>BS</td><td>CHF 22'080</td></tr>"
 "<tr><td>TI</td><td>CHF 22'506</td></tr><tr><td>GE</td><td>CHF 25'135</td></tr><tr><td>VD</td><td>CHF 25'370</td></tr></tbody></table>"
 "<p>Lo scarto supera gli <strong>CHF 8'000</strong> a stipendio identico. Nei cantoni con tariffi elevati (VD, GE) l’effetto forfettario dell’imposta alla fonte è particolarmente evidente – e la TOR con deduzioni effettive spesso particolarmente vantaggiosa. Al contrario, in un cantone favorevole con poche deduzioni, la TOR può comportare anche un’integrazione; la domanda è una <strong>decisione, non una garanzia</strong>.</p>"
 "<p><strong>Consiglio pratico:</strong> confrontate non solo l’imposta, ma anche se avete <strong>altri patrimoni o redditi</strong> (conto titoli, redditi da locazione, seconda attività). Tali redditi rendono la TOR obbligatoria in ogni caso – e vanno allora dichiarati integralmente.</p>"),
("Quando la TOR conviene – e quando non conviene",
 "<ul><li><strong>Sì, se:</strong> versate al pilastro 3a, avete premi assicurazione malattie elevati, spese professionali o alimenti, potete far valere figli o doppia attività – o dovete dichiarare patrimonio e redditi accessori.</li>"
 "<li><strong>Attenzione, se:</strong> potete far valere poche deduzioni e il vostro stipendio è vicino al tariffario. Una tassazione individuale può costare di più del forfait – l’integrazione è però in genere moderata.</li>"
 "<li><strong>No, se:</strong> siete già tassati ordinariamente (permesso A) o il termine del 31 marzo per l’anno in questione è già scaduto.</li></ul>"
 "<p>Non confondete la TOR con il <strong>ricalcolo dell’imposta alla fonte</strong>: se stipendio lordo, reddito determinante per l’aliquota o tariffario erano errati, entro il 31 marzo può essere domandato un ricalcolo – è una procedura di correzione degli errori senza dichiarazione completa e non sostituisce la TOR.</p>"
 "<p><strong>Prossimi passi:</strong> passate il vostro stipendio nel <a href=\"rechner.html\">calcolatore fiscale</a>, elencate tutte le deduzioni effettive e domandate la TOR entro il <strong>31 marzo</strong> all’uffico fiscale del vostro cantone di residenza. Fondamenti utili: <a href=\"quellensteuer-nov-zusatzabzuege.html\">recuperare deduzioni aggiuntive</a> e <a href=\"expats-steuern-schweiz.html\">imposte per expatriates</a>.</p>"),
]
CONTENT = {"de": DE, "en": EN, "fr": FR, "it": IT}
REL = ["quellensteuer-nov-zusatzabzuege.html", "expats-steuern-schweiz.html", "saeule-3a-jahresende-einzahlung-2026.html"]
os.chdir(REPO)
for lang in ("de", "en", "fr", "it"):
    at.build(lang, SLUG, TITLE[lang], META[lang], CONTENT[lang], related=REL, sources=SRC[lang])
print("build complete:", SLUG)
