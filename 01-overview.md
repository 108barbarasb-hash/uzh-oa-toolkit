# 01 · Projektüberblick

## Problemstellung

Die Open-Access-Landschaft an der UZH ist komplex:

- Über **zwei Dutzend Verträge** mit wissenschaftlichen Verlagen
  (Read & Publish, Gold-OA-Vereinbarungen, Institutional Memberships)
- **No-Deal-Situationen** mit einzelnen Verlagen
- **Funder-Anforderungen** von SNF, ERC, Horizon Europe
- **Grüner Weg** via ZORA als universelle Alternative

Forschende verlieren sich in dieser Vielfalt. Typische Fragen:

> *"Übernimmt die UZH die OA-Gebühren bei Genes & Development?"*
> *"Gibt es Sonderkonditionen bei Geopolitics (T&F)?"*
> *"Was ist mit Nature Communications nach der Springer-Verhandlung?"*
> *"Welche Artikeltypen sind im Vertrag inkludiert?"*

Die UB Zürich erhält wöchentlich gleichartige Anfragen.

## Lösungsidee

Das **UZH Open-Access Toolkit** bündelt das gesamte institutionelle Wissen
in einer maschinenlesbaren Datenbank und liefert es über drei Zugangswege
aus, die alle dieselbe Wahrheit teilen.

### Designprinzipien

1. **Eine Wahrheit, drei Auslieferungswege.** Alle Komponenten teilen
   dieselbe JSON-Datenstruktur. Wer die Verlagsdaten an einer Stelle
   aktualisiert, kann sie konsistent in alle drei Werkzeuge übernehmen.
2. **Single-File wo möglich.** Decision Tree und Chatbot sind je eine
   einzige HTML-Datei – keine Build-Pipeline, kein Server, kein npm.
3. **Daten und Logik getrennt.** Verlags- und Journal-Daten liegen in klar
   umgrenzten JavaScript-Objekten, die ohne Code-Verständnis editiert
   werden können.
4. **Konservativ.** Im Zweifel wird zur UB-Webseite verlinkt; die Tools
   ersetzen keine Beratung, sondern lenken den ersten Schritt.
5. **Offen.** Alle drei Komponenten sind unter MIT lizenziert und können
   von anderen Schweizer Hochschulen adaptiert werden.

## Komponenten im Überblick

```
                    UB Zürich: Verträge mit Verlagen
                    (Wahrheitsquelle, ub.uzh.ch)
                                 │
                                 ▼
                    ┌──────────────────────┐
                    │  oa_data.json        │
                    │  (25 Verlage,        │
                    │   9'464 Journals)    │
                    └─────────┬────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
  ┌────────────────┐  ┌─────────────────┐  ┌────────────────┐
  │  Decision Tree │  │     Chatbot     │  │   MCP-Server   │
  │                │  │                 │  │                │
  │  HTML/JS       │  │ HTML+ClaudeAPI  │  │ Python/FastMCP │
  │  Single-File   │  │ RAG-Approach    │  │ STDIO Protocol │
  │                │  │                 │  │                │
  │  Browser-only  │  │  Browser+LLM    │  │ Claude Desktop │
  │                │  │                 │  │ Cursor, …      │
  └────────────────┘  └─────────────────┘  └────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
   "Forschende       "Forschende mit       "Forschende mit
    klicken sich      Freitext-Fragen       Claude Desktop
    durch"            stellen"              im Workflow"
```

| Komponente | Zielgruppe | Wann nutzen? |
|------------|-----------|--------------|
| Decision Tree | Forschende, UB-Beratung | Strukturierte Selbst-Recherche |
| Chatbot | Forschende mit Freitext-Fragen | Schnelle Antwort auf konkrete Frage |
| MCP-Server | Power-User mit LLM-Workflow | Eingebettet in größere KI-Pipelines |

## Aktueller Stand (Datenversion 2026-06-21)

| Metrik | Wert |
|--------|------|
| Verlage gesamt | 25 |
| R&P-Vertrag aktiv | 17 |
| Gold-OA / Institutional Membership | 7 |
| No-Deal | 1 (SAGE) |
| Durchsuchbare Journals | 9'464 |
| Decision-Tree-Datei | ~440 KB |
| Chatbot-Datei | ~370 KB |
| MCP-Server-Paket | ~30 KB Code + 400 KB Daten |

## Highlights / Recent Changes

- **Juni 2026**: Neue Springer-Nature-Vereinbarung swissuniversities
  (3'000+ Zeitschriften, automatische OA-Überführung ab Januar 2026).
- **April 2026**: ACS-Vereinbarung 2026 mit 93 Journals aktiv.
- **2026**: Neue Institutional Memberships – Cogitatio Press, CSHL Press,
  Pensoft Publishers.
- **Januar 2026**: SAGE No-Deal – keine APC-Übernahme.

## Wahrheitsquelle

Maßgeblich für alle Vertragsdetails ist:
**[ub.uzh.ch/.../Vertraege-mit-Verlagen.html](https://www.ub.uzh.ch/de/wissenschaftlich-arbeiten/publizieren/Publikation-finanzieren/Vertraege-mit-Verlagen.html)**

Dieses Toolkit ist ein **Spiegel** dieser Seite und liefert einen
konsistenten Schnappschuss. Bei Diskrepanzen gilt die UB-Webseite.

## Weiter

→ [02 · Datenmodell](02-data-model.md)
