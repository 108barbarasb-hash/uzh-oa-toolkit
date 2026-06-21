# Decision Tree

Single-File HTML-Anwendung zur OA-Selbst-Recherche an der UZH.

## Schnellstart

```bash
# Im Browser öffnen — keine Installation nötig
open index.html
```

Oder auf einem statischen Webserver hosten.

## Was kann es?

- 25 Verlags-Kacheln mit Filtern (R&P aktiv, Gold-OA, In Verhandlung, No-Deal)
- Volltext-Suche über 9'464 Journal-Titel, inkl. Wildcards (`Equine*`)
- Interaktiver Entscheidungsbaum: Förderer → Affiliation → Verlag → Artikeltyp
- Detailansicht pro Verlag mit Vertragslaufzeit und UB-Link

## Architektur

Eine einzige HTML-Datei. Eingebettetes CSS und JavaScript, keine externen
Abhängigkeiten. Funktioniert offline.

Ausführliche Dokumentation: [`../docs/03-decision-tree.md`](../docs/03-decision-tree.md)

## Wartung

Wenn ein Publisher aktualisiert wird, ändert sich diese Datei.
**Anschließend immer den MCP-Server synchronisieren**:

```bash
cd ../mcp-server
python tools/extract_from_html.py \
    --html ../decision-tree/index.html \
    --output data/oa_data.json
```

Workflow im Detail: [`../docs/06-maintenance.md`](../docs/06-maintenance.md).

## Datenstand

Aktueller Datenstand: **21.06.2026** (siehe Header der HTML-Datei).
