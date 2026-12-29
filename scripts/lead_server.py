#!/usr/bin/env python3
"""steuerberatung.ch lead capture server.

POST /api/lead  -> stores lead in data/leads.jsonl, auto-replies to the sender,
                   notifies Pino by email (himalaya) AND Telegram, returns JSON.
GET  /health    -> {"ok": true, "version": N, "build_sha": full git SHA}
GET  /track     -> first-party pageview counter

Auto-reply language follows the submitted `lang` field (de/en/fr/it).
"""
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
import datetime
import threading
import time
import ipaddress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer as HTTPServer

import analytics

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
DATA = os.path.join(BASE, "data", "leads.jsonl")
ANALYTICS = os.path.join(BASE, "data", "analytics.jsonl")


def _build_sha():
    """Capture the commit served by this process at startup."""
    try:
        return subprocess.check_output(
            ["git", "-C", BASE, "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


BUILD_SHA = _build_sha()

# The lead endpoint is public, so every accepted record costs an SMTP turn and
# a support inbox follow-up. These limits are deliberately generous for real
# visitors (a household or office can share one IP) but stop sequential probes.
LEAD_IP_MAX_PER_HOUR = 5
LEAD_EMAIL_MAX_PER_DAY = 3
TAX_IP_MAX_PER_MINUTE = 60
TRACK_IP_MAX_PER_MINUTE = 60
LEAD_JSON_MAX_BYTES = 16 * 1024
TAX_JSON_MAX_BYTES = 32 * 1024
ALLOWED_ORIGINS = {
    "https://steuerberatung.ch",
    "https://www.steuerberatung.ch",
    "https://lead.steuerberatung.ch",
}
LOCAL_ORIGINS = {"http://127.0.0.1", "http://localhost"}
BLOCKED_EMAIL_DOMAINS = {
    "test.ch", "test.com", "example.com", "example.org", "example.net",
}
BLOCKED_NAME = re.compile(r"^(?:probe|test|sample|spam|dummy)(?:\d+)?$", re.I)
GENERIC_MESSAGES = {
    "test", "test test", "test123", "hello", "hallo", "ciao", "bonjour",
    "salut", "buongiorno", "spam", "sample", "dummy",
}
LEAD_SOURCES = {"", "lead-cta", "advertising"}

EMAIL_TO = "info@steuerberatung.ch"
EMAIL_FROM = "info@steuerberatung.ch"
EMAIL_ACCOUNT = "steuerberatung"   # himalaya account name
HIMALAYA = "/opt/homebrew/bin/himalaya"

VERSION = 4

# In-process, per-client abuse controls. The named tunnel terminates here, so
# CF-Connecting-IP is the useful client key; X-Forwarded-For is a fallback for
# local/direct deployments. A restart clears the window, which is intentional:
# this is a best-effort guard, not the only control (validation and the
# honeypot are stateless).
class SlidingWindowLimiter:
    def __init__(self, max_hits, window_seconds):
        self.max_hits = max_hits
        self.window_seconds = window_seconds
        self._hits = {}
        self._lock = threading.Lock()

    def allow(self, key, now=None):
        with self._lock:
            now = time.monotonic() if now is None else now
            for old_key, hits in list(self._hits.items()):
                hits = [hit for hit in hits if now - hit < self.window_seconds]
                if hits:
                    self._hits[old_key] = hits
                else:
                    del self._hits[old_key]
            hits = self._hits.get(key, [])
            if len(hits) >= self.max_hits:
                retry = max(1, int(self.window_seconds - (now - hits[0])))
                return False, retry
            hits.append(now)
            self._hits[key] = hits
            return True, 0


LEAD_IP_LIMITER = SlidingWindowLimiter(LEAD_IP_MAX_PER_HOUR, 60 * 60)
LEAD_EMAIL_LIMITER = SlidingWindowLimiter(LEAD_EMAIL_MAX_PER_DAY, 60 * 60 * 24)
TAX_IP_LIMITER = SlidingWindowLimiter(TAX_IP_MAX_PER_MINUTE, 60)
TRACK_IP_LIMITER = SlidingWindowLimiter(TRACK_IP_MAX_PER_MINUTE, 60)


def reset_rate_limits():
    """Test hook: start a clean window without restarting the HTTP server."""
    LEAD_IP_LIMITER._hits.clear()
    LEAD_EMAIL_LIMITER._hits.clear()
    TAX_IP_LIMITER._hits.clear()
    TRACK_IP_LIMITER._hits.clear()


def client_ip(headers, remote_addr):
    for header in ("CF-Connecting-IP", "X-Forwarded-For"):
        value = headers.get(header, "")
        if not value:
            continue
        candidate = value.split(",", 1)[0].strip()
        try:
            ipaddress.ip_address(candidate)
            return candidate
        except ValueError:
            continue
    try:
        return str(ipaddress.ip_address(remote_addr))
    except ValueError:
        return remote_addr or "unknown"


def origin_allowed(origin):
    if not origin:
        return True
    try:
        parsed = urllib.parse.urlparse(origin)
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https") or parsed.path not in ("", "/"):
        return False
    return origin.rstrip("/") in ALLOWED_ORIGINS or origin.rstrip("/") in LOCAL_ORIGINS

# ---------------------------------------------------------------- tax proxy
# Official ESTV Swiss Tax Calculator API (the same engine behind
# swisstaxcalculator.estv.admin.ch). We proxy it so the browser never needs a
# cross-origin call to a federal server and so results are cached: the simple
# calculator is a pure function of (year, location, relationship, confession,
# children ages, taxable income, fortune).
ESTV_API = ("https://swisstaxcalculator.estv.admin.ch/delegate/"
            "ost-integration/v1/lg-proxy/operation/c3b67379_ESTV")
ESTV_UA = "steuerberatung.ch-rechner/1.0"
TAX_YEARS = {2025, 2026}
CONFESSIONS = {"NONE": "NONE", "REFORMED": 1, "ROMAN_CATHOLIC": 2,
               "CHRIST_CATHOLIC": 3, "OTHERS": 5}
_tax_cache = {}
_KNOWN_LOCATION_IDS = None


def _known_location_ids():
    """Every TaxLocationID in the official ESTV factors feed.

    The range check in tax_calc is not a validity check: 999999999 sits inside
    [100000000, 999999999] but is not a real municipality, so ESTV answers
    HTTP 500 'SimpleTax Calculation Error' and the handler surfaced a 502
    (t_dbb536bd). Validate against the same dataset gen_locations.py is built
    from. An empty set means the fixture is unavailable — keep the old
    upstream path rather than rejecting every request.
    """
    global _KNOWN_LOCATION_IDS
    if _KNOWN_LOCATION_IDS is None:
        ids = set()
        try:
            src = os.path.join(BASE, "scripts", "fixtures",
                               "estv_raw_factors_2026.json")
            with open(src, encoding="utf-8") as fh:
                for row in json.load(fh).get("response", []):
                    ident = (row.get("Location") or {}).get("TaxLocationID")
                    if isinstance(ident, int):
                        ids.add(ident)
        except Exception:
            ids = set()
        _KNOWN_LOCATION_IDS = ids
    return _KNOWN_LOCATION_IDS


def _estv(op, body):
    key = op + "|" + json.dumps(body, sort_keys=True)
    hit = _tax_cache.get(key)
    if hit is not None:
        return hit
    req = urllib.request.Request(
        ESTV_API + "/" + op, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json", "User-Agent": ESTV_UA},
        method="POST")
    with urllib.request.urlopen(req, timeout=15) as r:
        out = json.loads(r.read().decode())
    if len(_tax_cache) > 5000:
        _tax_cache.clear()
    _tax_cache[key] = out
    return out


def tax_locations(q, year):
    """Autocomplete for municipalities/PLZ via the official location search."""
    r = _estv("API_searchLocation",
              {"Search": q[:80], "Language": 1, "TaxYear": year})
    seen, out = set(), []
    for x in r.get("response", []):
        ident = (x.get("TaxLocationID"))
        if ident in seen:
            continue
        seen.add(ident)
        out.append({"id": ident, "city": x.get("City", ""),
                    "zip": x.get("ZipCode", ""), "canton": x.get("Canton", "")})
        if len(out) >= 12:
            break
    return out


# ------------------------------------------------------- strict input validation
# Every numeric field below used to go through `int(data.get(k) or default)`,
# which silently truncated whatever a JSON caller actually sent: 85000.5 ->
# 85000, true -> 1, "" -> 0, -5 -> 0, "85000" -> 85000. The 2026-12-26 live
# probes behind t_7c2e2d62 / t_0df3db02 / t_0abf6a33 measured HTTP 200 for all
# of them, including `taxable=true` collapsing the known control from 10236 to
# 107 and `taxable=""` producing a zero-tax filing. A calculator must reject a
# malformed filing, never guess at it, so the JSON type is validated BEFORE any
# conversion and anything that is not the documented scalar returns a
# field-specific 400.


class _InvalidInput(Exception):
    """Carries the field-specific JSON 400 message."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def _number_like(text):
    """True when a string is a JSON number in disguise ('85000', '1.5', ' 5')."""
    try:
        float(text.strip())
        return True
    except (AttributeError, ValueError):
        return False


def _strict_int(raw, label, legacy):
    """Validate one numeric JSON field; return None for absent/null.

    Raises _InvalidInput for booleans, strings, fractional numbers and
    negatives. Integer-valued floats (85000.0) are accepted: JSON has no
    int/float split, only the fractional part is malformed.
    """
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise _InvalidInput("%s must be a whole number" % label)
    if isinstance(raw, (dict, list, tuple, set)):
        raise _InvalidInput("%s must not be empty" % label)
    if isinstance(raw, str):
        if _number_like(raw):
            raise _InvalidInput("%s must be a number, not a string" % label)
        raise _InvalidInput(legacy)
    if not isinstance(raw, (int, float)):
        raise _InvalidInput(legacy)
    if isinstance(raw, float) and not raw.is_integer():
        raise _InvalidInput("%s must be a whole number" % label)
    if raw < 0:
        raise _InvalidInput("%s must not be negative" % label)
    return int(raw)


def _strict_confession(raw):
    """Validate the confession field before the old str()/upper() coercion.

    `""`, `[]`, `{}` and `false` all used to fall through to `or "NONE"` and
    were silently read as a NONE filing.
    """
    if raw is None:
        return "NONE"
    if not isinstance(raw, str) or not raw.strip():
        raise _InvalidInput("confession must be a non-empty string")
    key = raw.strip().upper()
    if key not in CONFESSIONS:
        raise _InvalidInput("bad confession")
    return CONFESSIONS[key]


def _strict_age(raw):
    """Validate one child age (children=[...] entries and {age: ...} dicts)."""
    if isinstance(raw, bool):
        raise _InvalidInput("children age must be a whole number")
    if isinstance(raw, str):
        if _number_like(raw):
            raise _InvalidInput("children age must be a number, not a string")
        raise _InvalidInput("invalid children")
    if not isinstance(raw, (int, float)):
        raise _InvalidInput("invalid children")
    if isinstance(raw, float) and not raw.is_integer():
        raise _InvalidInput("children age must be a whole number")
    if raw < 0:
        raise _InvalidInput("children age must not be negative")
    return int(raw)


def _strict_ages(raw):
    """Validate the children list; None/absent means no children."""
    if raw is None:
        return []
    if isinstance(raw, bool) or not isinstance(raw, list):
        raise _InvalidInput("children must be a list")
    if len(raw) > 10:
        raise _InvalidInput("too many children")
    ages = []
    for child in raw:
        if isinstance(child, dict):
            if not child:
                ages.append({"Age": 10})
                continue
            age = child.get("age", 10)
            if age is None:
                ages.append({"Age": 10})
                continue
        else:
            age = child
        ages.append({"Age": max(0, min(25, _strict_age(age)))})
    return ages


def tax_calc(data):
    """Validate + forward one simple-tax case to the ESTV API."""
    if not isinstance(data, dict):
        return {"error": "invalid request"}
    try:
        year = _strict_int(data.get("year"), "year", "invalid year")
        if year is None:
            year = 2026
    except _InvalidInput as exc:
        return {"error": exc.message}
    if year not in TAX_YEARS:
        return {"error": "unsupported year"}
    try:
        loc_value = data.get("loc")
        if isinstance(loc_value, float) and not loc_value.is_integer():
            return {"error": "unknown location"}
        loc = int(loc_value or 0)
    except (TypeError, ValueError):
        return {"error": "unknown location"}
    if not (100000000 <= loc <= 999999999):
        return {"error": "unknown location"}
    known = _known_location_ids()
    if known and loc not in known:
        return {"error": "unknown location"}
    try:
        rel = _strict_int(data.get("rel"), "rel", "invalid relationship")
        if rel is None:
            rel = 1
    except _InvalidInput as exc:
        return {"error": exc.message}
    if rel not in (1, 2):
        return {"error": "bad relationship"}
    try:
        confession = _strict_confession(data.get("confession"))
    except _InvalidInput as exc:
        return {"error": exc.message}
    try:
        ages = _strict_ages(data.get("children"))
    except _InvalidInput as exc:
        return {"error": exc.message}
    try:
        taxable = _strict_int(data.get("taxable"), "taxable",
                              "invalid taxable income")
        if taxable is None:
            taxable = 0
        taxable = max(0, min(50_000_000, taxable))
    except _InvalidInput as exc:
        return {"error": exc.message}
    try:
        fortune = _strict_int(data.get("fortune"), "fortune", "invalid fortune")
        if fortune is None:
            fortune = 0
        fortune = max(0, min(100_000_000, fortune))
    except _InvalidInput as exc:
        return {"error": exc.message}
    r = _estv("API_calculateSimpleTaxes", {
        "TaxYear": year, "TaxLocationID": loc, "Relationship": rel,
        "Confession1": confession, "Confession2": 0, "Children": ages,
        "TaxableIncomeCanton": taxable, "TaxableIncomeFed": taxable,
        "TaxableFortune": fortune})
    resp = r.get("response")
    if not isinstance(resp, dict):
        return {"error": "upstream"}
    return {"ok": True, "tax": {
        "fed": resp.get("IncomeTaxFed", 0),
        "canton": resp.get("IncomeTaxCanton", 0),
        "city": resp.get("IncomeTaxCity", 0),
        "church": resp.get("IncomeTaxChurch", 0),
        "fortune": (resp.get("FortuneTaxCanton", 0) + resp.get("FortuneTaxCity", 0)
                    + resp.get("FortuneTaxChurch", 0)),
        "personal": resp.get("PersonalTax", 0),
        "total": resp.get("TotalNetTax", 0),
        "location": resp.get("Location", {}).get("City", ""),
        "year": year}}


def _env(name, default=""):
    """Read a value from the environment, falling back to ~/.hermes/.env."""
    v = os.environ.get(name)
    if v:
        return v.strip()
    try:
        path = os.path.expanduser("~/.hermes/.env")
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if line.startswith(name + "="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return default


TELEGRAM_TOKEN = _env("TELEGRAM_BOT_TOKEN") or _env("STEILE_TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT = _env("TELEGRAM_CHAT_ID") or "1213412684"


def valid_email(e):
    if not isinstance(e, str) or len(e) > 200 or any(c.isspace() for c in e):
        return False
    if e.count("@") != 1:
        return False
    local, domain = e.rsplit("@", 1)
    if not local or not domain or "." not in domain:
        return False
    return domain.lower() not in BLOCKED_EMAIL_DOMAINS


def _text(value, max_len):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise _InvalidInput("fields must be strings")
    return value.strip()[:max_len]


def validate_lead(data):
    """Return a fixed-schema lead or raise _InvalidInput for junk/probe data.

    The check is deliberately before store_lead()/auto_reply()/notify_*(): an
    rejected probe must never trigger an outbound message or a inbox record.
    """
    if not isinstance(data, dict):
        raise _InvalidInput("invalid request")
    # A filled hidden field is a bot in almost all cases. Absence is allowed
    # for old/cached clients; the browser adds it automatically.
    if data.get("company") not in (None, ""):
        raise _InvalidInput("spam check failed")
    try:
        name = _text(data.get("name"), 200)
        email = _text(data.get("email"), 200).lower()
        canton = _text(data.get("canton"), 50).upper()
        situation = _text(data.get("situation"), 100)
        message = _text(data.get("message"), 2000)
        lang = _text(data.get("lang"), 5).lower() or "de"
        page = _text(data.get("page"), 200)
        source = _text(data.get("source"), 20).lower()
    except _InvalidInput:
        raise
    if not name or BLOCKED_NAME.match(name):
        raise _InvalidInput("name and valid email required")
    if not valid_email(email):
        raise _InvalidInput("name and valid email required")
    if not situation:
        raise _InvalidInput("situation required")
    # Calculator/article CTA templates label their message optional. The browser
    # marks that shared submission path explicitly; contact and advertising forms
    # keep the original non-empty-message requirement. Empty CTA messages still
    # pass through _text(), while every non-empty message keeps the anti-spam
    # length and generic-content checks below.
    if source not in LEAD_SOURCES:
        raise _InvalidInput("unknown source")
    optional_cta_message = source == "lead-cta" and message == ""
    if not optional_cta_message and (
            len(message) < 12 or message.lower() in GENERIC_MESSAGES):
        raise _InvalidInput("message must contain a real enquiry")
    if lang not in ("de", "en", "fr", "it"):
        raise _InvalidInput("bad language")
    if data.get("consent") is not True:
        raise _InvalidInput("consent required")
    consent_ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return {
        "name": name,
        "email": email,
        "canton": canton,
        "situation": situation,
        "message": message,
        "lang": lang,
        "page": page,
        "source": source,
        "consent": True,
        "consent_ts": consent_ts,
    }


# ---------------------------------------------------------------- auto-reply
# Approval-before-promise is a deliberate business rule: Pino reviews every
# advertising request personally, so the reply commits to nothing but contact.
REPLY = {
    "de": {
        "subject": "Ihre Werbeanfrage bei steuerberatung.ch",
        "body": (
            "Guten Tag {name}\n\n"
            "Vielen Dank für Ihre Anfrage über steuerberatung.ch.\n\n"
            "Ihre Angaben sind bei uns eingegangen:\n"
            "  Kanton: {canton}\n"
            "  Anliegen: {situation}\n\n"
            "Konditionen auf einen Blick:\n"
            "  Mindestlaufzeit: 6 Monate\n"
            "  Mindestbudget: CHF 5'000 für 6 Monate\n"
            "  Keine Einmal- oder Kurzschaltungen unter diesem Betrag\n\n"
            "Was Sie dafür erhalten:\n"
            "  - Platzierung auf thematisch passenden Seiten (Steuern, Vorsorge,\n"
            "    Finanzen) in der von Ihnen gewählten Sprachregion\n"
            "  - Klar als Werbung gekennzeichnete Platzierung, keine versteckte\n"
            "    Beeinflussung der Ratgeber-Inhalte\n"
            "  - Auswertung der Einblendungen und Klicks nach Abschluss\n\n"
            "Passt das für Sie, dann antworten Sie bitte kurz auf diese E-Mail mit\n"
            "gewünschtem Umfang und Startzeitpunkt. Wir melden uns innerhalb von\n"
            "24 Stunden mit einem konkreten Vorschlag.\n\n"
            "Freundliche Grüsse\n"
            "steuerberatung.ch"
        ),
    },
    "en": {
        "subject": "Your advertising enquiry at steuerberatung.ch",
        "body": (
            "Hello {name}\n\n"
            "Thank you for your enquiry via steuerberatung.ch.\n\n"
            "We have received the following details:\n"
            "  Canton: {canton}\n"
            "  Request: {situation}\n\n"
            "Terms at a glance:\n"
            "  Minimum term: 6 months\n"
            "  Minimum budget: CHF 5'000 for 6 months\n"
            "  No one-off or short-run bookings below this amount\n\n"
            "What that includes:\n"
            "  - Placement on topically relevant pages (tax, retirement,\n"
            "    finance) in the language region of your choice\n"
            "  - Placement clearly marked as advertising; editorial content is\n"
            "    never influenced\n"
            "  - Impression and click reporting once the campaign ends\n\n"
            "If this works for you, simply reply to this email with the scope and\n"
            "start date you have in mind. We will come back within 24 hours with a\n"
            "concrete proposal.\n\n"
            "Kind regards\n"
            "steuerberatung.ch"
        ),
    },
    "fr": {
        "subject": "Votre demande de publicité sur steuerberatung.ch",
        "body": (
            "Bonjour {name}\n\n"
            "Merci beaucoup pour votre demande via steuerberatung.ch.\n\n"
            "Nous avons bien reçu les informations suivantes :\n"
            "  Canton : {canton}\n"
            "  Demande : {situation}\n\n"
            "Conditions en bref :\n"
            "  Durée minimale : 6 mois\n"
            "  Budget minimal : CHF 5'000 pour 6 mois\n"
            "  Aucune diffusion ponctuelle en dessous de ce montant\n\n"
            "Ce qui est compris :\n"
            "  - Diffusion sur des pages thématiquement pertinentes (fiscalité,\n"
            "    prévoyance, finances) dans la région linguistique de votre choix\n"
            "  - Emplacement clairement identifié comme publicité ; le contenu\n"
            "    rédactionnel n'est jamais influencé\n"
            "  - Rapport d'impressions et de clics à la fin de la campagne\n\n"
            "Si cela vous convient, répondez simplement à cet e-mail avec l'ampleur\n"
            "et la date de début souhaitées. Nous vous revenons dans les 24 heures\n"
            "avec une proposition concrète.\n\n"
            "Cordialement\n"
            "steuerberatung.ch"
        ),
    },
    "it": {
        "subject": "La Sua richiesta pubblicitaria su steuerberatung.ch",
        "body": (
            "Buongiorno {name}\n\n"
            "Grazie molte per la Sua richiesta tramite steuerberatung.ch.\n\n"
            "Abbiamo ricevuto i seguenti dati:\n"
            "  Cantone: {canton}\n"
            "  Richiesta: {situation}\n\n"
            "Condizioni in breve:\n"
            "  Durata minima: 6 mesi\n"
            "  Budget minimo: CHF 5'000 per 6 mesi\n"
            "  Nessuna pubblicazione singola al di sotto di questo importo\n\n"
            "Cosa comprende:\n"
            "  - Pubblicazione su pagine tematicamente pertinenti (fisco,\n"
            "    previdenza, finanze) nella regione linguistica da Lei scelta\n"
            "  - Posizionamento chiaramente contrassegnato come pubblicità; i\n"
            "    contenuti redazionali non vengono mai influenzati\n"
            "  - Rapporto su impression e clic al termine della campagna\n\n"
            "Se per Lei va bene, risponda semplicemente a questa e-mail indicando\n"
            "la portata e la data di inizio desiderate. La ricontatteremo entro 24\n"
            "ore con una proposta concreta.\n\n"
            "Cordiali saluti\n"
            "steuerberatung.ch"
        ),
    },
}

CTA_REPLY = {
    "de": {
        "subject": "Ihre Steuer-Anfrage bei steuerberatung.ch",
        "body": (
            "Guten Tag {name}\n\n"
            "Vielen Dank für Ihre Steuer-Anfrage über steuerberatung.ch.\n"
            "Wir haben Ihre Angaben und Ihre Einwilligung erhalten.\n\n"
            "Ihre Angaben:\n"
            "  Kanton: {canton}\n"
            "  Anliegen: {situation}\n\n"
            "Wir prüfen Ihre Anfrage und melden uns mit einer Rückmeldung "
            "zu Ihrem konkreten Anliegen.\n\n"
            "Freundliche Grüsse\n"
            "steuerberatung.ch"
        ),
    },
    "en": {
        "subject": "Your tax enquiry at steuerberatung.ch",
        "body": (
            "Hello {name}\n\n"
            "Thank you for your tax enquiry via steuerberatung.ch.\n"
            "We have received your details and your consent.\n\n"
            "Your details:\n"
            "  Canton: {canton}\n"
            "  Request: {situation}\n\n"
            "We will review your enquiry and respond with information "
            "relevant to your question.\n\n"
            "Kind regards\n"
            "steuerberatung.ch"
        ),
    },
    "fr": {
        "subject": "Votre demande fiscale sur steuerberatung.ch",
        "body": (
            "Bonjour {name}\n\n"
            "Merci beaucoup pour votre demande fiscale via steuerberatung.ch.\n"
            "Nous avons reçu vos données et votre consentement.\n\n"
            "Vos informations :\n"
            "  Canton : {canton}\n"
            "  Demande : {situation}\n\n"
            "Nous examinerons votre demande et vous fournirons une réponse "
            "pertinente à votre question.\n\n"
            "Cordialement\n"
            "steuerberatung.ch"
        ),
    },
    "it": {
        "subject": "La Sua richiesta fiscale su steuerberatung.ch",
        "body": (
            "Buongiorno {name}\n\n"
            "Grazie per la Sua richiesta fiscale tramite steuerberatung.ch.\n"
            "Abbiamo ricevuto i Suoi dati e il Suo consenso.\n\n"
            "I Suoi dati:\n"
            "  Cantone: {canton}\n"
            "  Richiesta: {situation}\n\n"
            "Convalideremo la richiesta e La contatteremo con una risposta "
            "riguardante il Suo quesito.\n\n"
            "Cordiali saluti\n"
            "steuerberatung.ch"
        ),
    },
}


def _send_mail(to_addr, subject, body, reply_to=""):
    """Send via himalaya. Best-effort, never raises.

    Delivery note (verified 2026-09-15): mail to pino@calzo.com IS delivered.
    mail.calzo.com accepts the recipient (250 Accepted) and hands it to that
    mailbox. What does NOT work is reading it back with the configured
    himalaya account: the login `openclaw@calzo.com` authenticates only for its
    own mailbox, and pino@calzo.com answers AUTHENTICATIONFAILED for the same
    credentials. So success/failure here reflects the SMTP handoff only —
    verifying actual arrival requires logging into pino@calzo.com separately.
    """
    try:
        headers = [
            f"From: {EMAIL_FROM}",
            f"To: {to_addr}",
            f"Subject: {subject}",
            "MIME-Version: 1.0",
            "Content-Type: text/plain; charset=utf-8",
        ]
        if reply_to:
            headers.append(f"Reply-To: {reply_to}")
        msg = "\n".join(headers) + "\n\n" + body
        r = subprocess.run(
            [HIMALAYA, "message", "send", "-a", EMAIL_ACCOUNT],
            input=msg.encode("utf-8"),
            capture_output=True, timeout=30)
        if r.returncode != 0:
            print("mail failed:", r.stderr.decode("utf-8", "ignore")[:200])
        return r.returncode == 0
    except Exception as e:
        print("mail failed:", e)
        return False


def auto_reply(lead):
    """Send the source-appropriate acknowledgement in the enquirer's language."""
    lang = (lead.get("lang") or "de").lower()[:2]
    templates = CTA_REPLY if lead.get("source") == "lead-cta" else REPLY
    tpl = templates.get(lang, templates["de"])
    name = lead.get("name") or ""
    body = tpl["body"].format(
        name=name,
        canton=lead.get("canton") or "-",
        situation=lead.get("situation") or "-",
    )
    return _send_mail(lead["email"], tpl["subject"], body, reply_to=EMAIL_TO)


def notify_email(lead):
    body = (
        "Neuer Lead steuerberatung.ch\n\n"
        f"Name: {lead.get('name','')}\n"
        f"E-Mail: {lead.get('email','')}\n"
        f"Kanton: {lead.get('canton','')}\n"
        f"Situation: {lead.get('situation','')}\n"
        f"Sprache: {lead.get('lang','de')}\n"
        f"Seite: {lead.get('page','')}\n\n"
        f"Nachricht: {lead.get('message','')}\n\n"
        f"Zeit: {lead.get('ts','')}\n"
    )
    return _send_mail(
        EMAIL_TO,
        f"[steuerberatung.ch] Neuer Lead: {lead.get('name','?')}",
        body,
    )


def notify_telegram(lead):
    """Ping the chat so a new lead is never missed. Best-effort."""
    if not TELEGRAM_TOKEN:
        return False
    text = (
        "Neuer Lead steuerberatung.ch\n\n"
        f"{lead.get('name','?')}\n"
        f"{lead.get('email','')}\n"
        f"Kanton: {lead.get('canton','-')} | Sprache: {lead.get('lang','de')}\n"
        f"Anliegen: {(lead.get('situation') or '-')[:200]}\n"
        f"Nachricht: {(lead.get('message') or '-')[:400]}\n"
        f"Seite: {lead.get('page','')}"
    )
    try:
        import urllib.parse as up
        payload = up.urlencode({
            "chat_id": TELEGRAM_CHAT,
            "text": text,
            "disable_web_page_preview": "true",
        }).encode()
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", data=payload)
        urllib.request.urlopen(req, timeout=20).read()
        return True
    except Exception as e:
        print("telegram failed:", e)
        return False


def store_lead(lead):
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    rec = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(), **lead}
    with open(DATA, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # close slow/malformed POST connections instead of pinning a worker
    def _json(self, code, obj, extra_headers=None):
        b = json.dumps(obj).encode()
        origin = self.headers.get("Origin", "")
        allow_origin = origin if origin in ALLOWED_ORIGINS else "https://steuerberatung.ch"
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", allow_origin)
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        for name, value in (extra_headers or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _read_json(self, max_bytes):
        """Bounded JSON reader; reject malformed/oversized bodies before parsing."""
        content_type = self.headers.get("Content-Type", "")
        if content_type.split(";", 1)[0].strip().lower() != "application/json":
            raise _InvalidInput("Content-Type must be application/json")
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            raise _InvalidInput("invalid Content-Length")
        if length < 0 or length > max_bytes:
            raise _InvalidInput("request body too large")
        raw = self.rfile.read(length) if length else b""
        try:
            return json.loads(raw.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise _InvalidInput("invalid json")

    def do_OPTIONS(self):
        self._json(204, {})

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/track":
            return self._track()
        if path == "/health":
            return self._json(
                200, {"ok": True, "version": VERSION, "build_sha": BUILD_SHA}
            )
        if path == "/api/tax/locations":
            # Same Origin allowlist as POST /api/tax: this is an unauthenticated
            # cross-origin proxy to the federal ESTV service, so a hostile origin
            # must be rejected before the query is parsed or tax_locations() runs.
            if not origin_allowed(self.headers.get("Origin")):
                return self._json(403, {"error": "request rejected"})
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            term = q.get("q", [""])[0]
            try:
                year = int(q.get("year", ["2026"])[0])
            except ValueError:
                year = 2026
            if not term:
                return self._json(400, {"error": "q required"})
            try:
                return self._json(200, {"ok": True,
                                        "locations": tax_locations(term, year)})
            except Exception:
                return self._json(503, {
                    "error": "official_tax_unavailable",
                    "detail": "Official ESTV is unavailable; estimate-only mode is active.",
                })
        return self._json(404, {"error": "not found"})

    def _track(self):
        if not origin_allowed(self.headers.get("Origin")):
            return self._json(403, {"error": "request rejected"})

        ip = client_ip(self.headers, self.client_address[0])
        allowed, retry = TRACK_IP_LIMITER.allow(ip)
        if not allowed:
            return self._json(429, {"error": "too many requests"},
                             {"Retry-After": str(retry)})

        parsed = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(parsed.query)
        page = q.get("p", [""])[0][:200]
        ref = q.get("r", [""])[0][:300]
        sid = q.get("sid", [""])[0][:64]
        rec = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "page": page, "ref": ref, "sid": sid}
        analytics.append_analytics(rec, base=os.path.dirname(ANALYTICS))
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def do_POST(self):
        if self.path not in ("/api/lead", "/api/tax"):
            return self._json(404, {"error": "not found"})
        try:
            data = self._read_json(
                LEAD_JSON_MAX_BYTES if self.path == "/api/lead" else TAX_JSON_MAX_BYTES)
        except _InvalidInput as exc:
            return self._json(400, {"error": exc.message})

        if not origin_allowed(self.headers.get("Origin")):
            return self._json(403, {"error": "request rejected"})

        ip = client_ip(self.headers, self.client_address[0])
        if self.path == "/api/tax":
            allowed, retry = TAX_IP_LIMITER.allow(ip)
            if not allowed:
                return self._json(429, {"error": "too many requests"},
                                 {"Retry-After": str(retry)})
            try:
                out = tax_calc(data)
                return self._json(200 if out.get("ok") else 400, out)
            except Exception:
                return self._json(503, {
                    "error": "official_tax_unavailable",
                    "detail": "Official ESTV is unavailable; estimate-only mode is active.",
                })

        allowed, retry = LEAD_IP_LIMITER.allow(ip)
        if not allowed:
            return self._json(429, {"error": "too many requests"},
                             {"Retry-After": str(retry)})
        try:
            lead = validate_lead(data)
        except _InvalidInput as exc:
            return self._json(400, {"error": exc.message})
        allowed, retry = LEAD_EMAIL_LIMITER.allow(lead["email"])
        if not allowed:
            return self._json(429, {"error": "too many requests"},
                             {"Retry-After": str(retry)})
        rec = store_lead(lead)
        replied = auto_reply(rec)     # acknowledgement to the enquirer
        emailed = notify_email(rec)   # lead notification to the site mailbox
        pinged = notify_telegram(rec)  # immediate chat ping (belt and braces)
        self._json(200, {"ok": True, "id": rec["ts"],
                         "replied": replied, "emailed": emailed, "pinged": pinged})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    analytics.retain()
    port = int(os.environ.get("PORT", "8090"))
    print(f"lead server on :{port} (v{VERSION})")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
