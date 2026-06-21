# 05 · MCP-Server

Der **MCP-Server** stellt die UZH-OA-Datenbank über das **Model Context
Protocol** (MCP) bereit. Damit können beliebige MCP-Clients (Claude Desktop,
Cursor, VS Code mit MCP-Plugin u.a.) direkt auf die Datenbank zugreifen.

📁 Verzeichnis: [`mcp-server/`](../mcp-server/)
📘 README: [`mcp-server/README.md`](../mcp-server/README.md)

## Was ist MCP?

Das **Model Context Protocol** ist ein offener Standard von Anthropic
(2024), der es LLMs erlaubt, mit externen Tools und Datenquellen zu
kommunizieren. Statt jeden LLM-Client einzeln zu integrieren, baut man
einen MCP-Server – und alle MCP-kompatiblen Clients können ihn nutzen.

> 🔗 Spezifikation: [modelcontextprotocol.io](https://modelcontextprotocol.io)

### Warum für die UZH?

Eine Forschende, die in ihrem lokalen Claude Desktop arbeitet, kann
jederzeit fragen *"Übernimmt die UZH die APCs bei Genes & Development?"* –
und Claude hat direkten Zugriff auf die offizielle Datenbank. Das ist
deutlich verlässlicher als ein LLM, das die Daten aus seinen Trainingsdaten
halluzinieren müsste.

## Architektur

```
┌─────────────────┐
│  Claude Desktop │  (oder anderer MCP-Client: Cursor, VS Code, ...)
└────────┬────────┘
         │ STDIO (MCP-Protokoll)
         ▼
┌─────────────────┐
│  uzh-oa-mcp     │  Python-Server (FastMCP)
│  ┌───────────┐  │
│  │  Tools    │  │  search_journal, check_oa_coverage, ...
│  ├───────────┤  │
│  │ Resources │  │  oa://publishers, oa://stats, ...
│  ├───────────┤  │
│  │  Prompts  │  │  oa_inquiry, publisher_overview
│  └─────┬─────┘  │
└────────┼────────┘
         │ liest
         ▼
┌─────────────────┐
│ oa_data.json    │  25 Publisher + 9'464 Journal-Titel
│ (~ 400 KB)      │  Stand: 21.06.2026
└─────────────────┘
```

Der Server kommuniziert über **STDIO** (Standard Input/Output) gemäß
MCP-Spezifikation 1.0. Jeder konforme Client wird unterstützt.

## Tools (5)

| Tool | Zweck |
|------|-------|
| `search_journal(query, max_results)` | Volltextsuche in 9'464 Titeln, mit Wildcard-Support (`*`) |
| `get_publisher_info(name)` | Komplette Vertragsinformationen zu einem Verlag |
| `check_oa_coverage(journal_name)` | **Hauptfunktion**: liefert definitive Aussage zur OA-Coverage |
| `list_publishers_by_status(status, quota)` | Verlage gefiltert nach Status/Kontingent |
| `get_oa_overview()` | Statistik-Übersicht (Anzahl Publisher, Verteilung) |

### Beispiel: `check_oa_coverage`

Input:

```python
check_oa_coverage("Genes & Development")
```

Output:

```json
{
  "covered": true,
  "certainty": "high",
  "journal": "Genes & Development",
  "publisher": "Cold Spring Harbor Laboratory Press (CSHL Press)",
  "status": "gold-oa",
  "status_label": "★ Gold-OA / Institutional Membership – kostenloses OA-Publizieren",
  "period": "01.01.2025 – 31.12.2027",
  "article_types": "Fully peer-reviewed Research, Review und Case-Study Articles",
  "conditions": [
    "Corresponding Author muss UZH-affiliiert sein.",
    "Reine Gold-OA / Institutional Membership: i.d.R. ohne Kontingent.",
    "Abgedeckte Journals: Genes & Development, Genome Research, RNA, Learning & Memory"
  ],
  "recommendation": "Publikation in 'Genes & Development' ist im Rahmen der Institutional Membership ...",
  "source": "..."
}
```

### Alias-Erkennung in `check_oa_coverage`

Damit auch Journals erkannt werden, die nicht in der Such-DB stehen
(z.B. Nature Communications), gibt es eine Alias-Fallback-Logik:

```python
PUBLISHER_ALIASES = {
    "nature": "Springer Nature",
    "bmc": "Springer Nature",
    "biomed central": "Springer Nature",
    "palgrave": "Springer Nature",
    "jacs": "American Chemical Society (ACS)",
    "acs": "American Chemical Society (ACS)",
    "rsc": "Royal Society of Chemistry",
    # ... weitere Aliase
}
```

Damit liefert `check_oa_coverage("Nature Communications")` korrekt
`covered: true, publisher: Springer Nature, certainty: medium`.

## Resources (3)

URIs, die LLMs als Kontextquellen laden können:

| URI | Inhalt |
|-----|--------|
| `oa://publishers` | Vollständige Liste aller 25 Verlage als JSON |
| `oa://stats` | Statistik-Übersicht |
| `oa://contracts-page` | Link & Beschreibung der offiziellen UB-Seite |

## Prompts (2)

Vordefinierte Konversations-Templates, die ein Client als Auswahl
anbieten kann:

| Prompt | Argumente | Verwendung |
|--------|-----------|-----------|
| `oa_inquiry(journal)` | Journal-Name | "Übernimmt die UZH die APC bei {journal}?" |
| `publisher_overview(publisher)` | Verlag | Vollständige Übersicht zu einem Verlag |

## Installation

### Voraussetzungen

- Python 3.10 oder neuer
- pip oder uv

### Schritt 1: Code holen

```bash
git clone https://github.com/<your-org>/uzh-oa-toolkit.git
cd uzh-oa-toolkit/mcp-server
```

### Schritt 2: Installieren

```bash
pip install -e .
```

Oder mit `uv`:

```bash
uv pip install -e .
```

### Schritt 3: Test

```bash
# Sollte ohne Fehler starten (Ctrl+C zum Beenden):
uzh-oa-mcp
```

## Setup mit Claude Desktop

Konfigurationsdatei editieren:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "uzh-oa": {
      "command": "uzh-oa-mcp",
      "args": []
    }
  }
}
```

Falls `uzh-oa-mcp` nicht auf dem PATH ist:

```json
{
  "mcpServers": {
    "uzh-oa": {
      "command": "python",
      "args": ["-m", "uzh_oa_mcp.server"],
      "cwd": "/absoluter/pfad/zu/mcp-server"
    }
  }
}
```

Claude Desktop neu starten. Im Chat-Fenster erscheint ein neues
🔌-Symbol, das den verbundenen Server anzeigt.

## Verwendung mit anderen MCP-Clients

### Cursor

In `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "uzh-oa": { "command": "uzh-oa-mcp" }
  }
}
```

### Programmatisch (Python)

```python
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command="uzh-oa-mcp", args=[])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List tools
            tools = await session.list_tools()
            print([t.name for t in tools.tools])

            # Call a tool
            result = await session.call_tool(
                "check_oa_coverage",
                arguments={"journal_name": "Nature Communications"},
            )
            print(result.content[0].text)

asyncio.run(main())
```

## Datenpflege

Die Daten liegen in `data/oa_data.json` und werden aus dem Decision Tree
HTML extrahiert. Workflow siehe [06 · Maintenance](06-maintenance.md).

### Datenstand prüfen

```bash
python -c "
from uzh_oa_mcp.server import get_oa_overview
import json
print(json.dumps(get_oa_overview(), indent=2, ensure_ascii=False))
"
```

## Code-Struktur

```
mcp-server/
├── pyproject.toml
├── README.md
├── LICENSE
├── data/
│   └── oa_data.json              # 25 Publisher + 9'464 Journals
├── tools/
│   └── extract_from_html.py      # Daten-Update aus HTML
└── uzh_oa_mcp/
    ├── __init__.py
    └── server.py                 # Hauptcode (FastMCP)
```

## Tests

Die GitHub-Actions-CI führt bei jedem Push einen Smoke-Test aus:

```bash
# Manuell (im Repo-Root):
cd mcp-server
python -c "
from uzh_oa_mcp.server import check_oa_coverage, get_oa_overview, search_journal
assert get_oa_overview()['publishers_total'] == 25
assert check_oa_coverage('Genes & Development')['covered'] is True
assert search_journal('Equine*', max_results=5)['total_matches'] >= 2
print('✓ Smoke tests passed')
"
```

## Limitierungen

- **Datenstand statisch**: 21.06.2026, manuelle Aktualisierung nötig
- **Titel-Coverage ~70%**: Bei `not_found` kann Vertrag trotzdem existieren
- **Sprache**: Antworten deutsch, Tool-Namen englisch (Konvention)
- **Funder-Bedingungen**: SNF/ERC/Horizon Europe nicht maschinell prüfbar

## Roadmap

Siehe [08 · Roadmap](08-roadmap.md).

## Weiter

→ [06 · Maintenance](06-maintenance.md)
