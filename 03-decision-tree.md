# 03 · Decision Tree

Der **Decision Tree** ist die älteste der drei Komponenten und das Rückgrat
des Systems. Eine einzige HTML-Datei mit eingebettetem CSS und JavaScript,
lauffähig in jedem Browser, offline einsetzbar, ohne Server oder Build-Tools.

📁 Verzeichnis: [`decision-tree/`](../decision-tree/)
🚀 Direkt öffnen: [`decision-tree/index.html`](../decision-tree/index.html)

## Funktionsumfang

- **Verlags-Übersicht** mit Statusbadges (R&P aktiv, Gold-OA, In Verhandlung, No-Deal)
- **Journal-Suche** über alle 9'464 Titel, inkl. **Wildcard-Support** (`Equine*`)
- **Interaktiver Entscheidungsbaum**: Affiliation → Verlag → Funder → Artikeltyp → Handlungsempfehlung
- **Detailansicht** pro Verlag mit Vertragslaufzeit, Kontingent, Artikeltypen und UB-Link
- **Institutional Memberships** als eigene Kategorie mit Badge 🏛
- **Funder-Compliance-Hinweise** (SNF, ERC, Horizon Europe)
- **Externe Tool-Empfehlungen** (JISC Open Policy Finder, ZORA für Grünen Weg)

## Architektur

Stack:

| Komponente | Technologie | Begründung |
|------------|-------------|------------|
| HTML-Struktur | HTML5 semantisch | Tab-Navigation via JS |
| Styling | CSS3 Custom Properties | UZH-Farben in `:root`, Dark-Mode-fähig |
| Logik | Vanilla JavaScript (ES2020) | Keine Framework-Abhängigkeit, langlebig |
| Datenhaltung | JS-Objekte im selben File | Editierbar ohne Tooling |
| Persistenz | Keine | Stateless – jeder Reload startet frisch |
| Hosting | Statisch oder lokal | Funktioniert per Doppelklick |

### Aufbau der HTML-Datei

Die Datei ist in vier Hauptabschnitte gegliedert (ca. 2'500 Zeilen):

| Bereich | Zeilen ca. | Inhalt |
|---------|------------|--------|
| `<style>` | 1–950 | Vollständiges CSS mit UZH-Variablen, Komponenten, Responsive Design |
| `<body>` HTML | 950–1500 | Tabs, Filter-UI, Such-UI mit JISC-Link, Banner, Stats |
| JavaScript: Daten | 1500–2100 | `publishers[]`, `journalTitleDB`, `pubNameMap` |
| JavaScript: Logik | 2100–2500 | Such-, Filter-, Decision-Tree-Renderer, Wildcard-Engine |

## Such-Logik

### Drei Such-Modi

1. **Substring-Match** (ohne `*`)
   - "Genes" findet "Genes & Development"
   - Bei Queries unter 6 Zeichen wird Word-Boundary erzwungen
     (verhindert dass "rna" auch "burnal" matched)

2. **Wildcard** (mit `*`)
   - `Equine*` findet alle Titel, die mit "Equine" beginnen
   - `*virus*` findet alle, die "virus" enthalten
   - `ACS*Nano` findet "ACS Applied Nano Materials", "ACS Nano" etc.

3. **Komplette Listung**
   - Alle Treffer aus `journalTitleDB` werden gelistet, nicht nur ein
     "Best Match"
   - Bei vielen Treffern (>12): kompakte scrollbare Liste
   - Bei wenigen Treffern: detaillierte Karten mit Status-Badge

### Implementierung

```javascript
function performSearch() {
    const rawQuery = document.getElementById('searchInput').value.trim();
    const query = rawQuery.toLowerCase();

    const hasWildcard = query.includes('*');
    let wildcardRegex = null;
    if (hasWildcard) {
        const escaped = query.replace(/[.+?^${}()|[\]\\]/g, '\\$&')
                              .replace(/\*/g, '.*');
        wildcardRegex = new RegExp('^' + escaped + '$', 'i');
    }

    const matchesText = (text) => {
        if (!text) return false;
        const t = text.toLowerCase();
        if (hasWildcard) return wildcardRegex.test(t);
        return t.includes(query);
    };

    // ... durchläuft publishers[] und journalTitleDB
}
```

## UI-Komponenten (CSS-Klassen)

| Komponente | CSS-Klasse | Funktion |
|-----------|-----------|----------|
| Publisher-Karte | `.publisher-card` | Eine Kachel pro Verlag im Grid |
| Status-Badge | `.badge`, `.badge-pending`, … | Farbige Pille |
| Filter-Button | `.filter-btn` | Filtert das Grid nach Status |
| Such-Input | `#searchInput` | Triggert journalTitleDB-Lookup |
| Decision-Result | `#decisionResult` | Container für Result-Rendering |
| Info-Box | `.funder-infobox` | Farbiger Hinweis im Result |
| Period-Label | `.period-label` | Datums-Pille (📅 / 🏛 für IM) |

## Decision-Tree-Pfad

Der Entscheidungsbaum führt durch mehrere Schritte:

```
1. Förderung?           SNF / ERC / Keine
        ↓
2. Affiliation?         UZH / Spital / Andere
        ↓
3. Verlag?              [Verlags-Auswahl]
        ↓
4. Artikeltyp?          Research / Review / Letter / …
        ↓
   ┌──────────────────────────────────────────────┐
   │ Ergebnis-Pfad je nach Verlags-Status:        │
   │  - 'active'  → R&P-Erfolg                    │
   │  - 'gold-oa' → Gold-OA-Erfolg                │
   │  - 'no-deal' → Grüner Weg empfohlen          │
   │  - 'pending' → UB kontaktieren               │
   └──────────────────────────────────────────────┘
```

Die universelle Funktion `renderDecisionResult()` erwartet ein
Konfigurationsobjekt mit den Feldern `kind, status, title, intro, boxes,
steps, primaryLink, secondaryLinks`. Das vereinheitlicht die Result-Optik
über alle vier Status-Varianten hinweg.

## Externe Tool-Empfehlungen

Direkt im UI verlinkt:

- **[JISC Open Policy Finder](https://openpolicyfinder.jisc.ac.uk/)** –
  Nachfolger von Sherpa Romeo, prüft Verlags-Policies und Embargofristen
- **[ZORA](https://www.zora.uzh.ch)** – Zurich Open Repository (Grüner Weg)
- **[UB Verträge mit Verlagen](https://www.ub.uzh.ch/de/wissenschaftlich-arbeiten/publizieren/Publikation-finanzieren/Vertraege-mit-Verlagen.html)** –
  Wahrheitsquelle

## Wartung

Siehe [06 · Maintenance](06-maintenance.md) für:

- Neuen Publisher hinzufügen
- Bestehenden Publisher aktualisieren
- Status-Wechsel (z.B. pending → active)
- Test-Checkliste vor Release

## Performance

- Lineare Suche über 9'464 Titel: ~5–20 ms auf modernen Browsern
- Bei größeren Listen oder wenn die DB auf ~50'000 Titel wächst,
  wäre Fuse.js oder ein Inverted Index zu erwägen
- Aktuell aber keine Engpässe

## Bekannte Limitierungen

- **Keine Persistenz**: keine Statistik über häufige Anfragen
- **Sprache nur Deutsch**: englische Forschende erhalten keine engl. Version
- **Keine WCAG-Validierung**: tastaturbedienbar, aber kein formales Audit
- **Substring-basierte Suche**: keine Fuzzy-Suche, Tippfehler-Toleranz fehlt

## Weiter

→ [04 · Chatbot](04-chatbot.md)
