# 07 · Datenquellen & externe Tools

Die maßgebliche Wahrheitsquelle für alle Vertragsdaten ist die UB-Webseite.
Alle anderen Quellen dienen der Ergänzung, Plausibilisierung und der
allgemeinen OA-Recherche.

## Primärquellen (UB Zürich)

| Quelle | Inhalt | Hinweis |
|--------|--------|---------|
| **[Verträge mit Verlagen](https://www.ub.uzh.ch/de/wissenschaftlich-arbeiten/publizieren/Publikation-finanzieren/Vertraege-mit-Verlagen.html)** | Übersicht aller R&P- und OA-Verträge | **Hauptreferenz** |
| [UB News](https://www.ub.uzh.ch/de/ueber-die-ub/news.html) | Aktuelle Meldungen zu neuen Verträgen, Kontingenten | Per RSS abonnierbar (empfehlenswert) |
| [Blog der UB Zürich](https://www.uzh.ch/blog/ub/) | Detaillierte Beiträge zu einzelnen Vereinbarungen | Oft mit Workflow-Anleitungen |
| `oa@ub.uzh.ch` | Direkter Draht zum Open-Science-Services-Team | Bei Unsicherheit |
| [ZORA](https://www.zora.uzh.ch) | Grüner Weg / Self-Archiving der UZH | Fallback für No-Deal-Verlage |

## Externe Tools (für Vertiefung)

| Tool | URL | Wozu? |
|------|-----|-------|
| **JISC Open Policy Finder** | [openpolicyfinder.jisc.ac.uk](https://openpolicyfinder.jisc.ac.uk/) | Nachfolger von Sherpa Romeo: Verlags-Policies, Embargofristen |
| **Sherpa Romeo** (legacy) | [v2.sherpa.ac.uk/romeo](https://v2.sherpa.ac.uk/romeo/) | Self-Archiving-Rechte (wird durch JISC ersetzt) |
| **DOAJ** | [doaj.org](https://doaj.org) | Verzeichnis seriöser Gold-OA-Journals (Filter gegen Predatory Publishers) |
| **Journal Checker Tool (JCT)** | [journalcheckertool.org](https://journalcheckertool.org) | Plan-S-Compliance pro Journal (für SNF/Horizon Europe) |
| **OpenAlex** | [openalex.org](https://openalex.org) | Bibliographische Daten + ISSN-Lookup, kostenlose API |
| **Consortium of Swiss Academic Libraries** | [consortium.ch](https://consortium.ch) | Quelle für offizielle Titellisten |

## Funder-spezifische Quellen

| Funder | URL | Wofür? |
|--------|-----|--------|
| Schweizerischer Nationalfonds (SNF) | [snf.ch](https://www.snf.ch) | Plan-S-Compliance, OA-Anforderungen |
| ERC / Horizon Europe | [ec.europa.eu](https://ec.europa.eu) | OA-Pflicht aus EU-Programmen |
| ChronosHub | [chronoshub.io](https://www.chronoshub.io/) | SNF-APC-Einreichungsportal |

## Datenfluss

```
UB Zürich Webseite                  ← Wahrheitsquelle
        │
        │  (manuelle Pflege durch UB-Team)
        ▼
decision-tree/index.html            ← Master-Datei in diesem Repo
        │
        │  python tools/extract_from_html.py
        ▼
mcp-server/data/oa_data.json        ← Synchronisierter JSON-Export
        │
        ├──→ MCP-Server (lädt direkt)
        │
        └──→ chatbot/index.html (eingebettet)
```

## Verlagsspezifische Quellen

Wenn man Details zu einem Verlag braucht (z.B. wie der OA-Workflow aussieht
oder welche Lizenzen verfügbar sind), sind die offiziellen Verlagsseiten
oft die beste Quelle:

| Verlag | OA-Info-Seite |
|--------|---------------|
| Springer Nature | [springernature.com/.../oa-agreements/switzerland](https://www.springernature.com/gp/open-science/oa-agreements/switzerland) |
| Wiley | [authorservices.wiley.com/.../csal-agreement](https://authorservices.wiley.com/author-resources/Journal-Authors/open-access/affiliation-policies-payments/csal-agreement.html) |
| Elsevier | [elsevier.com/.../switzerland](https://www.elsevier.com/about/policies-and-standards/open-access-agreements/switzerland-agreement) |
| Taylor & Francis | [tandfonline.com/.../switzerland](https://taylorandfrancis.com/our-policies/open-access-agreements/switzerland-consortium/) |
| Cambridge | [cambridge.org/.../switzerland](https://www.cambridge.org/core/services/open-access-policies/read-and-publish-agreements) |
| ACS | [pubs.acs.org/.../switzerland](https://pubs.acs.org/page/policy/openaccess/oa-agreements.html) |
| RSC | [rsc.org/.../switzerland](https://www.rsc.org/journals-books-databases/open-access/) |

## Beispiele aus der Realität

Anhand der **Anfragen-Sammlung der UB** (intern) zeigen sich die häufigsten
Recherche-Wege:

### Beispiel 1: "Wir wollen bei *Geopolitics* publizieren"

1. Suche im Decision Tree → trifft Taylor & Francis
2. Status `active` → APCs werden übernommen
3. Bedingung prüfen: Corresponding Author UZH-affiliiert
4. Artikeltyp prüfen: Forum-Artikel evtl. nicht abgedeckt → bei UB nachfragen

### Beispiel 2: "*Tierärztliche Praxis* bei Thieme – OA möglich?"

1. Suche im Decision Tree → kein Treffer
2. Thieme nicht in `publishers[]` → kein Vertrag
3. **Empfehlung**: Grüner Weg via ZORA (Self-Archiving der akzeptierten Version)
4. Verlagsspezifische Embargofrist via JISC Open Policy Finder prüfen

### Beispiel 3: "*Unterrichtswissenschaft* bei Springer – wurde abgelehnt"

1. Suche im Decision Tree → Springer Nature, `active`
2. Status sieht gut aus, aber Antrag wurde verweigert
3. **Wahrscheinlich**: Artikeltyp nicht inkludiert (einführender Beitrag in
   Themenschwerpunkt ≠ Research Article)
4. Bei UB rückfragen

## Weiter

→ [08 · Roadmap](08-roadmap.md)
