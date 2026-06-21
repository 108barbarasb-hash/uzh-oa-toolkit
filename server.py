"""
UZH Open-Access MCP Server
==========================

Ein Model-Context-Protocol-Server, der LLMs und KI-Assistenten Zugriff auf die
UZH-Open-Access-Datenbank gibt. Damit können Tools wie Claude Desktop, Cursor
oder andere MCP-Clients verlässlich Fragen zur OA-Übernahme bei der UZH
beantworten.

Datenstand: 21.06.2026 (entspricht OA_Decision_Tree_UZH_21062026.html)

Tools:
  - search_journal(query)            Sucht in 9'464 Journal-Titeln (inkl. Wildcards)
  - get_publisher_info(name)         Liefert alle Details zu einem Verlag
  - check_oa_coverage(journal)       Prüft, ob ein Journal OA-gedeckt ist
  - list_publishers_by_status(...)   Filtert Publisher nach Status
  - get_oa_overview()                Statistik-Übersicht

Resources:
  - oa://publishers                  Vollständige Publisher-Liste
  - oa://publisher/{name}            Einzelner Verlag
  - oa://stats                       Statistik
  - oa://contracts-page              Link zur offiziellen UB-Übersicht
"""

import json
import re
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

# ────────────────────────────────────────────────────────────────────
# Daten laden
# ────────────────────────────────────────────────────────────────────

DATA_PATH = Path(__file__).parent.parent / "data" / "oa_data.json"

with open(DATA_PATH, encoding="utf-8") as f:
    _DATA = json.load(f)

PUBLISHERS: list[dict] = _DATA["publishers"]
JOURNAL_DB: dict[str, list[str]] = _DATA["journalTitleDB"]
PUB_NAME_MAP: dict[str, Optional[str]] = _DATA["pubNameMap"]

UB_CONTRACTS_URL = (
    "https://www.ub.uzh.ch/de/wissenschaftlich-arbeiten/publizieren/"
    "Publikation-finanzieren/Vertraege-mit-Verlagen.html"
)
UB_CONTACT_EMAIL = "oa@ub.uzh.ch"

# ────────────────────────────────────────────────────────────────────
# Hilfsfunktionen
# ────────────────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    return (text or "").lower().strip()


def _build_wildcard_regex(query: str) -> Optional[re.Pattern]:
    """Wandelt 'Equine*' in /^equine.*$/i um."""
    if "*" not in query:
        return None
    escaped = re.escape(query.lower()).replace(r"\*", ".*")
    return re.compile(f"^{escaped}$", re.IGNORECASE)


def _matches(text: str, query: str, wildcard: Optional[re.Pattern]) -> bool:
    t = _normalize(text)
    q = _normalize(query)
    if wildcard:
        return bool(wildcard.match(t))
    if len(q) < 6:
        # Kurze Queries: Word-Boundary, damit "jacs" nicht in "jaco" matched
        return bool(re.search(rf"\b{re.escape(q)}", t))
    return q in t


def _resolve_publisher_display_name(internal_name: str) -> Optional[str]:
    return PUB_NAME_MAP.get(internal_name, internal_name)


def _find_publisher_object(display_name: str) -> Optional[dict]:
    return next((p for p in PUBLISHERS if p["name"] == display_name), None)


def _status_label(status: str) -> str:
    return {
        "active": "✓ R&P-Vertrag aktiv – APCs werden übernommen",
        "gold-oa": "★ Gold-OA / Institutional Membership – kostenloses OA-Publizieren",
        "no-deal": "⚠ No-Deal – APCs werden NICHT übernommen",
        "pending": "⏳ In Verhandlung",
    }.get(status, status)


# ────────────────────────────────────────────────────────────────────
# MCP-Server
# ────────────────────────────────────────────────────────────────────

mcp = FastMCP(
    "UZH-OA",
    instructions=(
        "Du bist verbunden mit der Open-Access-Vertragsdatenbank der "
        "Universität Zürich. Nutze diese Tools, um konkrete Fragen von "
        "UZH-Forschenden zur Übernahme von Artikelgebühren (APCs) zu "
        "beantworten. Bei Unsicherheit verweise auf "
        f"{UB_CONTRACTS_URL} und {UB_CONTACT_EMAIL}."
    ),
)


# ════════════════════════════════════════════════════════════════════
# TOOLS
# ════════════════════════════════════════════════════════════════════

@mcp.tool()
def search_journal(query: str, max_results: int = 20) -> dict:
    """
    Sucht in der Datenbank von ~9'500 Journal-Titeln nach passenden Einträgen.
    Unterstützt Wildcards: 'Equine*' findet alle Journals, die mit 'Equine' beginnen.

    Args:
        query: Suchbegriff (z.B. "Genes & Development", "JACS", "Equine*")
        max_results: Maximale Trefferzahl (Default: 20)

    Returns:
        dict mit 'query', 'total_matches' und 'matches' (Liste von
        {title, publisher, status, period}).
    """
    if not query or len(query.strip()) < 2:
        return {
            "query": query,
            "error": "Query zu kurz (mind. 2 Zeichen).",
            "matches": [],
        }

    wildcard = _build_wildcard_regex(query)
    hits = []

    for internal_pub, titles in JOURNAL_DB.items():
        display = _resolve_publisher_display_name(internal_pub)
        if not display:
            continue
        pub_obj = _find_publisher_object(display)
        for title in titles:
            if _matches(title, query, wildcard):
                hits.append({
                    "title": title.title(),
                    "publisher": display,
                    "status": pub_obj["status"] if pub_obj else "unknown",
                    "status_label": _status_label(pub_obj["status"]) if pub_obj else None,
                    "period": pub_obj["period"] if pub_obj else None,
                })
                if len(hits) >= max_results:
                    break
        if len(hits) >= max_results:
            break

    return {
        "query": query,
        "total_matches": len(hits),
        "wildcard_used": wildcard is not None,
        "matches": hits,
        "note": (
            f"Nicht alle Verlage haben vollständige Titellisten in der Datenbank. "
            f"Bei keinem Treffer ggf. direkt nach Verlag suchen oder "
            f"{UB_CONTRACTS_URL} konsultieren."
        ),
    }


@mcp.tool()
def get_publisher_info(publisher_name: str) -> dict:
    """
    Liefert vollständige Vertragsinformationen zu einem Verlag.

    Args:
        publisher_name: Name des Verlags (z.B. "Springer Nature", "Wiley",
                       "ACS"). Teilweise Übereinstimmung erlaubt.

    Returns:
        Vollständiges Publisher-Objekt mit Status, Zeitraum, Kontingent,
        Artikeltypen, Notiz und URL. Bei Mehrdeutigkeit: Liste der Kandidaten.
    """
    q = _normalize(publisher_name)
    if not q:
        return {"error": "Kein Publisher-Name angegeben."}

    # Exakter Match
    exact = next(
        (p for p in PUBLISHERS if _normalize(p["name"]) == q),
        None,
    )
    if exact:
        return _enrich_publisher(exact)

    # Substring-Matches
    matches = [p for p in PUBLISHERS if q in _normalize(p["name"])]
    if not matches:
        # Erstes-Token-Heuristik
        matches = [
            p for p in PUBLISHERS
            if any(tok in q for tok in _normalize(p["name"]).split() if len(tok) > 3)
        ]

    if len(matches) == 1:
        return _enrich_publisher(matches[0])

    if len(matches) > 1:
        return {
            "ambiguous": True,
            "query": publisher_name,
            "candidates": [{"name": p["name"], "status": p["status"]} for p in matches],
            "hint": "Bitte präzisieren – mehrere Treffer.",
        }

    return {
        "found": False,
        "query": publisher_name,
        "message": (
            f"'{publisher_name}' ist nicht in der UZH-Vertragsdatenbank gelistet. "
            f"Das bedeutet typischerweise: kein Read-&-Publish-Vertrag und keine "
            f"automatische APC-Übernahme. Bitte direkt bei der UB nachfragen: "
            f"{UB_CONTACT_EMAIL} oder auf {UB_CONTRACTS_URL} prüfen."
        ),
        "alternatives": _suggest_similar_publishers(q),
    }


def _enrich_publisher(p: dict) -> dict:
    """Fügt einem Publisher-Objekt eine lesbare Status-Beschreibung hinzu."""
    return {
        **p,
        "status_label": _status_label(p["status"]),
        "conditions_summary": _conditions_summary(p),
    }


def _conditions_summary(p: dict) -> list[str]:
    """Generiert Bedingungs-Liste für die Antwort an Forschende."""
    conds = []
    if p["status"] == "active":
        conds.append("Corresponding Author muss UZH-affiliiert sein (inkl. assoziierte Spitäler).")
        conds.append("Das Acceptance Date ist relevant (nicht das Submission Date).")
        if p["quota"] == "capped":
            conds.append("Artikelkontingent ist limitiert – ggf. vor Einreichung Status bei UB prüfen.")
        if p["quota"] == "unlimited":
            conds.append("Unlimitiertes Artikelkontingent.")
        conds.append(f"Inkludierte Artikeltypen: {p['articleTypes']}")
    elif p["status"] == "gold-oa":
        conds.append("Corresponding Author muss UZH-affiliiert sein.")
        conds.append("Reine Gold-OA / Institutional Membership: i.d.R. ohne Kontingent.")
        if p.get("journals"):
            conds.append(f"Abgedeckte Journals: {', '.join(p['journals'])}")
    elif p["status"] == "no-deal":
        conds.append("APCs werden NICHT übernommen.")
        conds.append("Empfehlung: Grüner Weg via ZORA (https://www.zora.uzh.ch).")
    elif p["status"] == "pending":
        conds.append("Vertragsstatus ist aktuell unklar – bitte bei UB nachfragen.")
    return conds


def _suggest_similar_publishers(q: str, k: int = 3) -> list[str]:
    """Schlägt ähnliche Publisher-Namen vor (einfache Levenshtein-Heuristik)."""
    def score(name: str) -> int:
        n = _normalize(name)
        common = sum(1 for c in set(q) if c in n)
        return common
    ranked = sorted(PUBLISHERS, key=lambda p: -score(p["name"]))
    return [p["name"] for p in ranked[:k]]


@mcp.tool()
def check_oa_coverage(journal_name: str) -> dict:
    """
    Hauptfunktion: Prüft, ob für ein konkretes Journal die OA-Gebühren von der
    UZH übernommen werden. Kombiniert Journal-Lookup und Publisher-Status.

    Args:
        journal_name: Name des Journals (z.B. "Nature Communications",
                     "Genes & Development", "Magnetic Resonance in Medicine")

    Returns:
        Strukturiertes Resultat mit definitiver Empfehlung (covered/not_covered/uncertain).
    """
    if not journal_name or len(journal_name.strip()) < 3:
        return {"error": "Journal-Name zu kurz (mind. 3 Zeichen)."}

    # Schritt 1: Direkte Suche
    search_result = search_journal(journal_name, max_results=5)
    matches = search_result["matches"]

    if not matches:
        # Fallback: prüfe, ob im Journal-Namen ein Verlagshinweis steckt
        # Erweitert um häufige Aliase und Sub-Imprints
        PUBLISHER_ALIASES = {
            "nature": "Springer Nature",
            "bmc": "Springer Nature",
            "biomed central": "Springer Nature",
            "palgrave": "Springer Nature",
            "springeropen": "Springer Nature",
            "jacs": "American Chemical Society (ACS)",
            "acs": "American Chemical Society (ACS)",
            "rsc": "Royal Society of Chemistry",
            "iop": "IOP Publishing",
            "aip": "AIP Publishing",
            "bmj": "BMJ",
            "lippincott": "Lippincott Williams & Wilkins",
            "wolters kluwer": "Lippincott Williams & Wilkins",
            "cambridge": "Cambridge University Press",
            "oxford": "Oxford University Press",
            "elsevier": "Elsevier",
            "cell press": "Elsevier",
            "lancet": "Elsevier",
            "wiley": "Wiley",
            "taylor & francis": "Taylor & Francis",
            "taylor and francis": "Taylor & Francis",
            "routledge": "Taylor & Francis",
            "sage": "SAGE",
            "karger": "Karger",
            "brill": "Brill",
            "de gruyter": "De Gruyter",
            "plos": "PLOS",
            "mdpi": "MDPI",
        }
        jn = _normalize(journal_name)
        for alias, pub_name in PUBLISHER_ALIASES.items():
            if alias in jn:
                p = _find_publisher_object(pub_name)
                if p:
                    return {
                        "covered": p["status"] in ("active", "gold-oa"),
                        "certainty": "medium",
                        "journal": journal_name,
                        "publisher_match": p["name"],
                        "matched_via_alias": alias,
                        "status": p["status"],
                        "status_label": _status_label(p["status"]),
                        "period": p["period"],
                        "recommendation": _recommendation(p, journal_name, exact_match=False),
                        "note": (
                            f"Journal '{journal_name}' nicht direkt in der Titel-DB, "
                            f"aber Verlag '{p['name']}' über Schlüsselwort '{alias}' "
                            f"erkannt. Empfehlung: Verlag verifizieren."
                        ),
                        "source": p.get("url") or UB_CONTRACTS_URL,
                    }

        # Letzter Versuch: direkte Publisher-Namens-Erkennung
        for p in PUBLISHERS:
            if _normalize(p["name"]) in _normalize(journal_name):
                return {
                    "covered": p["status"] in ("active", "gold-oa"),
                    "certainty": "low",
                    "journal": journal_name,
                    "publisher_match": p["name"],
                    "status": p["status"],
                    "status_label": _status_label(p["status"]),
                    "recommendation": _recommendation(p, journal_name, exact_match=False),
                    "note": (
                        f"Journal '{journal_name}' nicht direkt in DB gefunden, aber "
                        f"Verlag '{p['name']}' aus Namen erkannt. Bitte verifizieren."
                    ),
                    "source": p.get("url") or UB_CONTRACTS_URL,
                }

        return {
            "covered": None,
            "certainty": "unknown",
            "journal": journal_name,
            "message": (
                f"Das Journal '{journal_name}' wurde in der UZH-Datenbank nicht "
                f"gefunden. Möglicherweise existiert kein UZH-Vertrag mit dem "
                f"Verlag, oder das Journal ist in der Titelliste nicht erfasst."
            ),
            "recommendation": (
                f"Bitte direkt bei der UB anfragen ({UB_CONTACT_EMAIL}) oder die "
                f"Vertragsübersicht konsultieren: {UB_CONTRACTS_URL}"
            ),
            "alternative": "Grüner Weg via ZORA (https://www.zora.uzh.ch) immer möglich.",
            "source": UB_CONTRACTS_URL,
        }

    # Schritt 2: Bester Treffer auswerten
    top = matches[0]
    pub = _find_publisher_object(top["publisher"])
    if not pub:
        return {"error": "Publisher-Objekt nicht gefunden", "top_match": top}

    covered = pub["status"] in ("active", "gold-oa")
    return {
        "covered": covered,
        "certainty": "high",
        "journal": top["title"],
        "publisher": pub["name"],
        "status": pub["status"],
        "status_label": _status_label(pub["status"]),
        "period": pub["period"],
        "article_types": pub["articleTypes"],
        "conditions": _conditions_summary(pub),
        "recommendation": _recommendation(pub, journal_name, exact_match=True),
        "alternative_matches": [m for m in matches[1:] if m["publisher"] != top["publisher"]],
        "source": pub.get("url") or UB_CONTRACTS_URL,
        "important_note": pub.get("note", ""),
    }


def _recommendation(pub: dict, journal: str, exact_match: bool) -> str:
    if pub["status"] == "active":
        prefix = "Die UZH übernimmt die APC-Gebühren" if exact_match else "Voraussichtlich übernimmt die UZH die APC-Gebühren"
        return (
            f"{prefix} für '{journal}' im Rahmen der Read-&-Publish-Vereinbarung "
            f"mit {pub['name']} ({pub['period']}). "
            f"Wichtig: Corresponding Author UZH-affiliiert, Acceptance Date im "
            f"Vertragszeitraum, Artikeltyp inkludiert."
        )
    if pub["status"] == "gold-oa":
        return (
            f"Publikation in '{journal}' ist im Rahmen der "
            f"{pub.get('membershipType', 'Gold-OA-Vereinbarung')} mit {pub['name']} "
            f"kostenlos möglich – ohne APC-Rechnung. Corresponding Author muss UZH-affiliiert sein."
        )
    if pub["status"] == "no-deal":
        return (
            f"Bei '{journal}' (Verlag: {pub['name']}) besteht KEIN UZH-Vertrag. "
            f"APCs werden nicht übernommen. Empfehlung: Grüner Weg via ZORA "
            f"(Self-Archiving des akzeptierten Manuskripts) – kostenlos."
        )
    return f"Status '{pub['status']}' – bitte bei der UB nachfragen ({UB_CONTACT_EMAIL})."


@mcp.tool()
def list_publishers_by_status(
    status: Optional[str] = None,
    quota: Optional[str] = None,
) -> dict:
    """
    Listet Publisher gefiltert nach Status oder Kontingent.

    Args:
        status: 'active', 'gold-oa', 'no-deal', 'pending' oder None für alle
        quota: 'unlimited', 'capped', 'no-deal' oder None für alle

    Returns:
        Gefilterte Liste mit Name, Status, Period, URL.
    """
    filtered = PUBLISHERS
    if status:
        filtered = [p for p in filtered if p["status"] == status]
    if quota:
        filtered = [p for p in filtered if p["quota"] == quota]

    return {
        "filter": {"status": status, "quota": quota},
        "count": len(filtered),
        "publishers": [
            {
                "name": p["name"],
                "status": p["status"],
                "status_label": _status_label(p["status"]),
                "period": p["period"],
                "quota": p["quota"],
                "url": p.get("url"),
            }
            for p in filtered
        ],
    }


@mcp.tool()
def get_oa_overview() -> dict:
    """
    Gibt eine Statistik-Übersicht über alle UZH-OA-Vereinbarungen.

    Returns:
        Aggregierte Zahlen: Total, nach Status, abgedeckte Journals, etc.
    """
    by_status: dict[str, int] = {}
    by_quota: dict[str, int] = {}
    total_journals = 0
    for p in PUBLISHERS:
        by_status[p["status"]] = by_status.get(p["status"], 0) + 1
        by_quota[p["quota"]] = by_quota.get(p["quota"], 0) + 1
        total_journals += p.get("count", 0)

    return {
        "data_version": "21.06.2026",
        "publishers_total": len(PUBLISHERS),
        "publishers_by_status": by_status,
        "publishers_by_quota": by_quota,
        "journals_total_estimated": total_journals,
        "journals_in_searchable_db": sum(len(t) for t in JOURNAL_DB.values()),
        "main_source": UB_CONTRACTS_URL,
        "contact": UB_CONTACT_EMAIL,
        "important_recent_changes": [
            "Juni 2026: Neue nationale Vereinbarung mit Springer Nature (3'000+ Zeitschriften, automatische OA-Überführung ab Januar 2026).",
            "Januar 2026: Neue Gold-OA-Vereinbarung mit PLOS (kein Kontingent).",
            "2026: Neue Institutional Memberships – Cogitatio Press, CSHL Press, Pensoft Publishers.",
            "Januar 2026: SAGE No-Deal – keine APC-Übernahme.",
        ],
    }


# ════════════════════════════════════════════════════════════════════
# RESOURCES (lesbare Datenquellen)
# ════════════════════════════════════════════════════════════════════

@mcp.resource("oa://publishers")
def resource_publishers() -> str:
    """Vollständige Publisher-Liste als JSON."""
    return json.dumps(
        [_enrich_publisher(p) for p in PUBLISHERS],
        ensure_ascii=False,
        indent=2,
    )


@mcp.resource("oa://publisher/{name}")
def resource_publisher(name: str) -> str:
    """Einzelner Publisher als JSON."""
    result = get_publisher_info(name)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.resource("oa://stats")
def resource_stats() -> str:
    """Statistik-Übersicht als JSON."""
    return json.dumps(get_oa_overview(), ensure_ascii=False, indent=2)


@mcp.resource("oa://contracts-page")
def resource_contracts_url() -> str:
    """Link und Beschreibung der offiziellen UB-Vertragsseite."""
    return json.dumps({
        "title": "UB Zürich – Verträge mit Verlagen",
        "url": UB_CONTRACTS_URL,
        "description": (
            "Offizielle Übersicht aller Open-Access-Vereinbarungen der UZH. "
            "Maßgebliche Wahrheitsquelle – wird laufend aktualisiert."
        ),
        "contact": UB_CONTACT_EMAIL,
        "data_snapshot_in_this_server": "21.06.2026",
    }, ensure_ascii=False, indent=2)


# ════════════════════════════════════════════════════════════════════
# PROMPTS (vordefinierte Konversations-Templates)
# ════════════════════════════════════════════════════════════════════

@mcp.prompt()
def oa_inquiry(journal: str) -> str:
    """Vorlage für eine typische OA-Anfrage zu einem konkreten Journal."""
    return (
        f"Übernimmt die UZH die Open-Access-Artikelgebühren (APC) "
        f"für eine Publikation in der Zeitschrift '{journal}'? "
        f"Bitte prüfe Verlag, Status, Kontingent und etwaige Bedingungen "
        f"(z.B. Corresponding-Author-Affiliation, inkludierte Artikeltypen). "
        f"Nutze dafür die check_oa_coverage-Funktion."
    )


@mcp.prompt()
def publisher_overview(publisher: str) -> str:
    """Vorlage für eine Übersichtsanfrage zu einem Verlag."""
    return (
        f"Welche Open-Access-Konditionen gelten an der UZH für den Verlag "
        f"'{publisher}'? Bitte gib mir Status, Vertragslaufzeit, "
        f"Artikelkontingent und inkludierte Artikeltypen. Nutze get_publisher_info."
    )


# ════════════════════════════════════════════════════════════════════
# Entry Point
# ════════════════════════════════════════════════════════════════════

def main():
    """Startet den MCP-Server via STDIO (für Claude Desktop u.ä.)."""
    mcp.run()


if __name__ == "__main__":
    main()
