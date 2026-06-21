# 06 · Maintenance

Dieses Dokument beschreibt die häufigsten Wartungs-Aufgaben für das
UZH OA Toolkit.

## Übersicht der Workflows

| Aufgabe | Aufwand | Häufigkeit |
|---------|---------|-----------|
| Neuen Publisher hinzufügen | 30–60 Min | Mehrmals/Jahr |
| Status-Wechsel | 10–20 Min | Mehrmals/Jahr |
| Titelliste eines Verlags aktualisieren | 30–90 Min | 1–2× pro Jahr |
| Daten in MCP-Server synchronisieren | 1 Min | Nach jeder Änderung |
| Test-Checkliste vor Release | 15 Min | Vor jedem Release |
| UB-Webseite gegenchecken | 10 Min | Quartalsweise |

---

## Workflow 1: Neuen Publisher hinzufügen

Beispiel: Fiktiver "Beispiel Press" mit 3 Journals und Institutional Membership.

### Schritt 1 – Verlagsobjekt in `publishers[]`

Datei: `decision-tree/index.html` (suchen nach `const publishers = [`).

Eintrag thematisch passend einfügen (z.B. neben anderen Gold-OA-Verlagen):

```javascript
{
    name: 'Beispiel Press',
    count: 3,
    quota: 'unlimited',
    status: 'gold-oa',
    period: '01.01.2026 – 31.12.2028',
    articleTypes: 'Research Articles, Reviews',
    note: 'Institutional Membership: UZH-Angehörige publizieren ohne APC.',
    membershipType: 'Institutional Membership | Open Access Publisher',
    journals: [
        'Journal of Examples',
        'Beispiel Reviews',
        'Open Science Letters'
    ]
},
```

### Schritt 2 – Titel in `journalTitleDB`

Suchen nach `const journalTitleDB = {`. **Alle Titel lowercase**, mit
gängigen Schreibvarianten:

```javascript
"Beispiel Press": [
    "journal of examples",
    "beispiel reviews",
    "open science letters",
    "osl"  // Abkürzung – wichtig!
],
```

### Schritt 3 – Mapping in `pubNameMap`

Suchen nach `const pubNameMap = {`:

```javascript
'Beispiel Press': 'Beispiel Press',
```

> Wenn der DB-Schlüssel anders heißen soll als der Anzeige-Name (z.B. weil
> der Anzeigename Klammern enthält), kann hier gemapped werden:
> `'Beispiel Press': 'Beispiel Press (BP)',`

### Schritt 4 – Im Browser testen

```bash
open decision-tree/index.html
```

Checks:

- [ ] HTML-Datei speichern (UTF-8 beibehalten – kein BOM!)
- [ ] Browser-Konsole F12: keine JS-Fehler
- [ ] Filter „Gold OA" prüfen, ob neue Karte erscheint
- [ ] Suche nach einem der neuen Titel testen (auch mit Wildcard: `Beispiel*`)
- [ ] Auf die Karte klicken: Detailansicht zeigt alle 3 Journals
- [ ] Decision-Tree-Pfad über die Karte durchlaufen

### Schritt 5 – MCP-Server synchronisieren

```bash
cd mcp-server
python tools/extract_from_html.py \
    --html ../decision-tree/index.html \
    --output data/oa_data.json
```

Output:

```
📖 Lese HTML: ../decision-tree/index.html
  ✓ 26 Publisher          ← +1!
  ✓ 9467 Journal-Titel    ← +3
  ✓ 21 Namens-Mappings    ← +1
💾 Geschrieben: data/oa_data.json (396 KB)
```

### Schritt 6 – Chatbot-HTML neu generieren

> Das Chatbot-HTML enthält die DB direkt eingebettet. Beim Update muss
> die Datei neu gebaut werden. Skript folgt – aktuell manuell ersetzen
> in `chatbot/index.html`:
>
> 1. JSON-String von `oa_data.json` extrahieren
> 2. In `chatbot/index.html` die Konstanten `PUBLISHERS`, `JOURNAL_DB`,
>    `PUB_NAME_MAP` ersetzen
>
> Empfohlene Automatisierung als nächster Roadmap-Punkt.

### Schritt 7 – CHANGELOG ergänzen

```markdown
## [Unreleased]

### Hinzugefügt
- Neuer Verlag "Beispiel Press" mit 3 Journals als Institutional Membership
  (gültig 01.01.2026 – 31.12.2028).
```

### Schritt 8 – Commit & PR

```bash
git checkout -b feat/add-beispiel-press
git add .
git commit -m "feat(data): add Beispiel Press (IM, 3 journals)

Source: UB-News vom DD.MM.2026
URL: https://www.ub.uzh.ch/de/ueber-die-ub/news/beispiel-press"
git push origin feat/add-beispiel-press
```

PR öffnen, CI durchlaufen lassen, Review einholen, mergen.

---

## Workflow 2: Status-Wechsel (z.B. pending → active)

Beispiel: Springer Nature wechselte von No-Deal zu Active R&P. Solche
Wechsel betreffen typischerweise 3-5 Felder des Publisher-Objekts.

### In `decision-tree/index.html`

```javascript
// Vorher:
{
    name: 'Springer Nature',
    count: 2096,
    quota: 'no-deal',
    status: 'no-deal',
    period: 'No-Deal seit 01.01.2026',
    note: 'Die R&P-Vereinbarung endete am 31.12.2025. ...',
    url: '...'
}

// Nachher:
{
    name: 'Springer Nature',
    count: 3000,
    quota: 'unlimited',
    status: 'active',
    period: 'Neue Vereinbarung seit Juni 2026 (rückwirkend ab 01.01.2026)',
    articleTypes: 'Research Articles, Review Articles, ...',
    note: 'NEU Juni 2026: swissuniversities hat eine neue ...',
    url: 'https://www.ub.uzh.ch/de/ueber-die-ub/news/springer2026'
}
```

### ⚠️ Wichtig: weitere Stellen prüfen!

Status-Wechsel betreffen oft auch UI-Texte im HTML, die hardcodiert sind:

1. **Banner auf Home-Seite** – No-Deal-Liste anpassen:
   ```html
   <ul>
       <li><strong>SAGE</strong> — seit 01.01.2026</li>
       <!-- Springer Nature hier ENTFERNEN -->
   </ul>
   ```
2. **Info-Section** – "Wichtige Punkte"-Block aktualisieren
3. **Decision-Tree-Pfade** – z.B. SNF-Hinweise prüfen:
   ```javascript
   // Vorher: "No-Deal Springer Nature & SAGE"
   // Nachher: "No-Deal SAGE"
   ```
4. **Stat-Cards** – "16 Aktive R&P" → "17 Aktive R&P" etc.

### Such-Befehl für alle Stellen

Um nichts zu vergessen:

```bash
# Im Repo-Root:
grep -n "Springer\|springer" decision-tree/index.html | grep -i "no-deal\|nodeal"
```

---

## Workflow 3: Titelliste eines Verlags aktualisieren

Verlage liefern Titellisten typischerweise als Excel oder CSV. Workflow am
Beispiel ACS-Liste:

### Schritt 1 – Excel laden und normalisieren

```python
import pandas as pd
import re

# 1. Excel laden (Header-Zeile prüfen!)
df = pd.read_excel('ACS_titlelist_2026.xlsx', header=7)
df = df.dropna(subset=['Title']).reset_index(drop=True)

# 2. Titel normalisieren
titles = []
for t in df['Title']:
    t = str(t).strip()
    # Hinweise wie "(new in 2026)" entfernen
    t = re.sub(r'\s*\(new in \d{4}\)\s*', '', t, flags=re.I)
    # Trailing footnote digits entfernen
    t = re.sub(r'\d+$', '', t).strip()
    titles.append(t.lower())

# 3. Deduplizieren
seen, out = set(), []
for t in titles:
    if t not in seen:
        seen.add(t); out.append(t)

# 4. Gängige Abkürzungen ergänzen (manuell)
extras = ['jacs', 'j. am. chem. soc.', 'j. org. chem.', ...]
for e in extras:
    if e not in seen:
        out.append(e)
```

### Schritt 2 – In `journalTitleDB` einsetzen

JS-Array generieren und im HTML ersetzen:

```javascript
import json
print(json.dumps(out, ensure_ascii=False, indent=4))
```

### Schritt 3 – `count`-Feld im Publisher-Objekt anpassen

```javascript
{
    name: 'American Chemical Society (ACS)',
    count: 93,    // ← neue Anzahl
    ...
}
```

---

## Workflow 4: MCP-Server-Sync

Nach **jeder** Änderung in `decision-tree/index.html`:

```bash
cd mcp-server
python tools/extract_from_html.py \
    --html ../decision-tree/index.html \
    --output data/oa_data.json
```

Dann MCP-Server neu starten (Claude Desktop neu öffnen).

---

## Workflow 5: Test-Checkliste vor Release

| Test | Komponente | Erwartung |
|------|-----------|-----------|
| Browser-Konsole F12 öffnen | Decision Tree | Keine JS-Errors |
| Alle Filter durchklicken | Decision Tree | Karten reduzieren sich korrekt |
| Suche „Wildcard*" testen | Decision Tree | Liefert ≥1 Treffer |
| Auf jede neue Karte klicken | Decision Tree | Detailansicht vollständig |
| Decision-Tree-Pfad durchlaufen | Decision Tree | Result-Pfad sinnvoll |
| Mobil-Ansicht (DevTools) | Decision Tree + Chatbot | Kein Overflow |
| `uzh-oa-mcp` starten | MCP-Server | Server startet ohne Crash |
| `check_oa_coverage("JACS")` | MCP-Server | covered=true, publisher=ACS |
| `get_oa_overview()` | MCP-Server | Korrekte Anzahl Publisher |
| Chatbot: Frage zu neuem Verlag | Chatbot | Antwort plausibel + Quelle |
| `pip install -e .` neu durchführen | MCP-Server | Installation erfolgreich |
| CI-Pipeline grün | Alle | Alle Tests passieren |

---

## Workflow 6: Quartals-Review

Alle 3 Monate die UB-Webseite gegenchecken:

1. Aktuelle Liste der Verträge mit Verlagen aufrufen:
   https://www.ub.uzh.ch/de/wissenschaftlich-arbeiten/publizieren/Publikation-finanzieren/Vertraege-mit-Verlagen.html
2. Mit `publishers[]` im Repo vergleichen
3. Diskrepanzen als [DATA-Issue](../.github/ISSUE_TEMPLATE/data_update.md) anlegen
4. Bei größeren Änderungen: PR-Schritte (Workflows 1–4) durchführen

> **Tipp**: Den UB-News-RSS abonnieren, um Vertragsneuigkeiten frühzeitig
> mitzubekommen.

---

## Versionierung

Bei jeder substantiellen Änderung:

1. Eintrag in `CHANGELOG.md`
2. Bei breaking changes: Major-Version (1.x.x → 2.0.0)
3. Bei neuen Features: Minor (1.4.0 → 1.5.0)
4. Bei reinen Datenupdates / Bugfixes: Patch (1.4.0 → 1.4.1)
5. Git-Tag erstellen: `git tag v1.5.0 && git push --tags`

## Häufige Fehler

| Fehler | Ursache | Fix |
|--------|---------|-----|
| "Verlag fehlt in Suche" | Eintrag in `journalTitleDB` vergessen | Schritt 2 nachholen |
| "Suche findet nichts" | Eintrag in `pubNameMap` vergessen | Schritt 3 nachholen |
| "Karte erscheint nicht" | Eintrag in `publishers[]` vergessen | Schritt 1 nachholen |
| MCP zeigt alte Daten | Sync vergessen | Workflow 4 ausführen |
| UTF-8-Probleme | Editor speichert nicht als UTF-8 | Editor-Einstellung prüfen |
| JS-Syntax-Fehler | Trailing Comma fehlt oder zu viel | Browser-Konsole prüfen |

## Weiter

→ [07 · Datenquellen](07-data-sources.md)
