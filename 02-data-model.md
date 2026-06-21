# 02 · Datenmodell

Alle drei Komponenten arbeiten mit derselben Datenstruktur. Dieses Dokument
ist die **Referenz** für jede Person, die Daten ergänzt oder die Tools
weiterentwickelt.

## Drei zentrale Strukturen

| Name | Inhalt | Größe |
|------|--------|-------|
| `publishers[]` | Verlagskatalog mit Vertragsdetails | 25 Einträge |
| `journalTitleDB` | Lookup-DB für die Suche | 9'464 Titel über 20 Verlage |
| `pubNameMap` | Mapping interner Namen → Anzeige-Namen | 20 Einträge |

Im Decision Tree liegen alle drei als JavaScript-Konstanten direkt in der
HTML-Datei. Daraus wird `mcp-server/data/oa_data.json` extrahiert (siehe
[06 · Maintenance](06-maintenance.md)), das vom MCP-Server und Chatbot
konsumiert wird.

---

## `publishers[]` – Verlagskatalog

Ein Array von 25 Objekten. Jedes Objekt beschreibt einen Verlag vollständig.

### Beispiel: Read & Publish

```javascript
{
    name: 'Wiley',
    count: 1900,
    quota: 'unlimited',
    status: 'active',
    period: '2025–2027',
    articleTypes: 'Research Articles, Review Articles, Short Communications, ...',
    note: 'NEU: R&P-Vertrag seit Juni 2025 (rückwirkend ab 01.01.2025), ...',
    url: 'https://www.ub.uzh.ch/de/ueber-die-ub/news/read-publish-wiley2025.html'
}
```

### Beispiel: Institutional Membership

```javascript
{
    name: 'Cold Spring Harbor Laboratory Press (CSHL Press)',
    count: 4,
    quota: 'unlimited',
    status: 'gold-oa',
    period: '01.01.2025 – 31.12.2027',
    articleTypes: 'Fully peer-reviewed Research, Review und Case-Study Articles',
    note: 'Institutional Membership beim Open-Access-Publisher CSHL Press: ...',
    membershipType: 'Institutional Membership | Open Access Publisher',
    journals: [
        'Genes & Development',
        'Genome Research',
        'RNA',
        'Learning & Memory'
    ]
}
```

### Felder im Detail

| Feld | Typ | Pflicht? | Bedeutung |
|------|-----|----------|-----------|
| `name` | String | ✅ | Eindeutiger Anzeigename des Verlags |
| `count` | Number | ✅ | Anzahl abgedeckter Zeitschriften (für Kachel-Anzeige) |
| `quota` | String | ✅ | `'unlimited'` \| `'capped'` \| `'no-deal'` |
| `status` | String | ✅ | `'active'` \| `'gold-oa'` \| `'no-deal'` \| `'pending'` |
| `period` | String | ✅ | Vertragslaufzeit als Text, z.B. `'01.01.2026 – 31.12.2026'` |
| `articleTypes` | String | ✅ | Komma-getrennte Liste inkludierter Artikeltypen |
| `note` | String | ✅ | Erklärtext, wird in Detailansicht und Result angezeigt |
| `url` | String | ⬜ | Link zur UB-Originalmeldung (empfohlen!) |
| `journals` | Array<String> | ⬜ | Konkrete Journal-Namen (nur für IM/Gold-OA mit kleinen Listen) |
| `membershipType` | String | ⬜ | Z.B. `'Institutional Membership | Open Access Publisher'` |

### Statuswerte

| Status | Bedeutung | Visualisierung |
|--------|-----------|----------------|
| `active` | Read-&-Publish-Vertrag aktiv; APCs werden übernommen | ✓ Grünes Badge |
| `gold-oa` | Gold-OA-Vereinbarung oder Institutional Membership; OA kostenlos möglich | ★ Goldenes Badge |
| `no-deal` | Kein Vertrag; APCs werden nicht übernommen | ⚠ Rotes Badge |
| `pending` | In Verhandlung | ⏳ Gelbes Badge |

### Quota-Werte

| Quota | Bedeutung |
|-------|-----------|
| `unlimited` | Unbegrenztes Artikelkontingent (oder Gold-OA ohne Limit) |
| `capped` | Limitiertes Kontingent – vor Einreichung bei UB Status prüfen |
| `no-deal` | Kein Vertrag |

---

## `journalTitleDB` – Such-Datenbank

```javascript
const journalTitleDB = {
  "Wiley": [
    "equine veterinary education",
    "equine veterinary journal",
    "magnetic resonance in medicine",
    // ... 1'893 weitere Titel
  ],
  "American Chemical Society (ACS)": [
    "journal of the american chemical society",
    "jacs",                          // Abkürzung
    "j. am. chem. soc.",             // Alternative Schreibweise
    "acs nano",
    // ... 103 weitere Titel
  ],
  // ... 18 weitere Verlage
};
```

### Wichtige Regeln

1. **Alle Titel lowercase normalisiert.** Die Suche normalisiert die
   User-Eingabe ebenfalls und matched per `includes()` bzw. Wildcard-Regex.
2. **Abkürzungen als eigene Einträge.** Z.B. `'jacs'` neben dem vollen
   Namen, damit die Suche beide Schreibweisen findet.
3. **Schreibvarianten pflegen.** "Genes & Development" und "Genes and
   Development" sollten beide drin sein.
4. **Verlags-Schlüssel ist interner DB-Name**, nicht zwingend der
   Anzeigename. Mapping via `pubNameMap`.

### Aktuelle Coverage

| Verlag | Titel |
|--------|-------|
| Elsevier | 2'715 |
| Taylor & Francis | 2'540 |
| Wiley | 1'893 |
| Cambridge University Press | 451 |
| Oxford University Press | 370 |
| Lippincott Williams & Wilkins | 341 |
| Brill | 288 |
| De Gruyter | 259 |
| American Chemical Society (ACS) | 107 |
| Karger | 93 |
| John Benjamins | 87 |
| IOP Publishing | 78 |
| Pensoft Publishers | 66 |
| Royal Society of Chemistry | 58 |
| BMJ | 50 |
| AIP Publishing | 30 |
| OA_misc | 16 |
| SCOAP3 | 11 |
| Cold Spring Harbor Laboratory Press | 6 |
| Cogitatio Press | 5 |
| **Total** | **9'464** |

> ⚠️ **Hinweis**: Nicht alle Journals aller Verlage sind in der DB. Springer
> Nature (3'000+ Zeitschriften) hat aktuell keinen Titel-Index – der LLM
> erkennt die Zugehörigkeit per Name-Match ("Nature ...", "BMC ...").

---

## `pubNameMap` – Verlagsnamen-Aliase

```javascript
const pubNameMap = {
  'Wiley': 'Wiley',
  'American Chemical Society (ACS)': 'American Chemical Society (ACS)',
  'Cold Spring Harbor Laboratory Press': 'Cold Spring Harbor Laboratory Press (CSHL Press)',
  'OA_misc': null,          // null = Keine Anzeige, interner Bucket
  // ...
};
```

### Zweck

- **Interner DB-Schlüssel** → **Anzeigename** in der UI
- Erlaubt unterschiedliche Schlüssel-Schreibweisen (z.B. "Cold Spring
  Harbor Laboratory Press" als kompakter Key) ohne den User-facing Namen
  zu verlieren
- `null` als Wert versteckt den Eintrag in der UI (für interne Buckets
  wie `OA_misc`)

---

## Konsistenz-Regel: Drei Stellen ändern!

> 🚨 **Häufigster Fehler bei Erweiterungen**: nur eine Stelle ändern.

Wenn ein neuer Verlag hinzugefügt wird, muss er an **drei Stellen**
eingetragen werden:

1. `publishers[]` für Kachel-Anzeige und Result-Rendering
2. `journalTitleDB` für die Titel-Suche
3. `pubNameMap` für die Namens-Auflösung

Wird eine Stelle vergessen, funktioniert ein Teilaspekt nicht. Beispiel:
fehlt Eintrag in `pubNameMap`, findet die Titel-Suche nichts, weil der
Anzeige-Name nicht aufgelöst werden kann.

Ausführliche Anleitung: [06 · Maintenance](06-maintenance.md).

---

## JSON-Form (`oa_data.json`)

Der MCP-Server und der Chatbot konsumieren die Daten als JSON:

```json
{
  "publishers": [ /* publishers[] hier */ ],
  "journalTitleDB": { /* journalTitleDB hier */ },
  "pubNameMap": { /* pubNameMap hier */ }
}
```

Dieser JSON wird mit `tools/extract_from_html.py` aus der HTML-Datei
generiert – siehe [06 · Maintenance](06-maintenance.md).

## Weiter

→ [03 · Decision Tree](03-decision-tree.md)
