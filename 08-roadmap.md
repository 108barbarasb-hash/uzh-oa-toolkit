# 08 · Roadmap & offene Punkte

## Bekannte Limitierungen

### Architektur

- **Manuelle Synchronisation**: Bei jedem Vertragsupdate müssen die Daten
  in drei Komponenten aktualisiert werden. Wünschenswert wäre ein
  zentraler JSON-Master mit automatischer Generierung der HTML-Datei.
- **Titel-Coverage ~70%**: Nicht alle Journals der gelisteten Verlage
  sind in der Such-DB. Bei Suchanfragen ohne Treffer wird auf die
  UB-Seite verwiesen.
- **Keine Persistenz**: Decision Tree und Chatbot speichern nichts –
  keine Statistik über häufige Anfragen.

### UX

- **Sprachbeschränkung**: UI/Antworten sind ausschließlich Deutsch.
  Englischsprachige Forschende erhalten keine englische Version.
- **Keine WCAG-Validierung**: Tastaturbedienbarkeit ist gegeben,
  formales Accessibility-Audit fehlt.
- **Substring-basierte Suche**: keine Fuzzy-Suche, Tippfehler-Toleranz fehlt.

### Operatives

- **Chatbot API-Key**: Bei Hosting außerhalb von Claude.ai wird ein
  Backend-Proxy benötigt.
- **MCP-Datenstand statisch**: 21.06.2026, manuelle Aktualisierung nötig.
- **Funder-Bedingungen**: SNF/ERC/Horizon Europe werden erwähnt, aber
  nicht maschinell geprüft.

## Empfohlene nächste Schritte

### Kurzfristig (1–3 Monate)

- [ ] **Chatbot-Daten-Sync automatisieren**
  Skript schreiben, das bei `extract_from_html.py` auch das Chatbot-HTML
  regeneriert. Reduziert Maintenance auf eine Stelle.
- [ ] **Quartals-Review-Termin**
  Festen Termin im Kalender hinterlegen: 1. Werktag im Quartal,
  Abgleich mit UB-Webseite.
- [ ] **Feedback-Kanal im UI**
  Mailto-Link im Footer der Tools, damit Forschende Fehler melden können.
- [ ] **UB-News-RSS abonnieren**
  In das interne UB-Postfach, damit Vertragsneuigkeiten zeitnah einfließen.
- [ ] **Test-Suite mit pytest**
  Aktuell nur Smoke-Test in CI. Ausbauen mit:
  - Unit-Tests für `findJournals`, `buildContext`
  - Integration-Tests gegen den MCP-Server
  - Snapshot-Tests für Decision-Tree-Output

### Mittelfristig (3–9 Monate)

- [ ] **Mehrsprachigkeit (DE/EN)**
  i18n-Schicht mit JSON-basierter Übersetzung, da UZH international ist.
- [ ] **JISC-Integration im MCP-Server**
  Zusätzliches Tool `check_self_archiving_policy(journal)`, das per
  JISC-API die Self-Archiving-Rechte abruft.
- [ ] **Statistik-Modul**
  Anonymisiertes Logging häufiger Suchen für Priorisierung. Datenschutz-
  konzept muss vorab geklärt werden.
- [ ] **Mobile-First-Redesign**
  Decision Tree und Chatbot funktionieren mobil, aber sind nicht optimiert.
- [ ] **Auto-Sync-Skript**
  Crawler, der die UB-Seite parst und Diffs zur lokalen DB anzeigt.
  Heuristisch – muss manuell bestätigt werden.

### Langfristig (9+ Monate)

- [ ] **Master-JSON statt Daten in HTML**
  Architektur-Umbau: `oa_data.json` wird zur einzigen Wahrheitsquelle,
  Decision-Tree-HTML wird daraus generiert (z.B. via einfaches
  Build-Skript). Vereinfacht Wartung dramatisch.
- [ ] **PDF-Export der Chatbot-Antwort**
  Forschende können das Beratungs-Resultat als PDF an Kolleg:innen
  weiterleiten.
- [ ] **Slack-Bot mit MCP-Backend**
  Interne UB-Beratung via Slack-Integration, gleicher MCP-Server im
  Backend.
- [ ] **UB-Beratungsstellen-Dashboard**
  Statistik, häufigste Fragen, beliebte Verlage – operativer Nutzen
  für das OA-Team.
- [ ] **Adaption durch andere Schweizer Hochschulen**
  Toolkit so verallgemeinern, dass UB Basel, ETH, EPFL, Uni Genf etc.
  ihre eigene Instanz mit eigenen Daten betreiben können. Konfigurations-
  schicht für Institution-spezifische Texte/Farben.

## Ideen-Backlog

| Idee | Aufwand | Nutzen |
|------|---------|--------|
| Mehrsprachigkeit (DE/EN) | Mittel | Hoch |
| JCT-API-Integration | Hoch | Hoch |
| Druckbare Empfehlung (PDF-Export) | Niedrig | Mittel |
| Fuzzy-Suche (Fuse.js) | Niedrig | Mittel |
| Verlagskarten mit Logos | Niedrig | Niedrig (kosmetisch) |
| Statistik-Dashboard für UB intern | Hoch | Hoch |
| ZORA-API-Integration (Self-Archiving-Check) | Hoch | Mittel |
| OpenAlex-Lookup für unbekannte Journals | Mittel | Mittel |
| Dark-Mode | Niedrig | Mittel |
| Chrome Extension (Quick-Check beim Browsen) | Hoch | Mittel |
| Browser-Plugin für Editorial Manager / ScholarOne | Sehr hoch | Hoch |

## Architekturentscheidungen für die Zukunft

### Sollte das Toolkit ein Backend bekommen?

**Pro Backend (Python/Node.js + Datenbank):**
- Persistenz für Statistiken
- API-Key sicher verwahrt (kein Proxy-Boilerplate)
- Live-Aktualisierung der Daten ohne Re-Deploy
- Skaliert besser bei steigender Nutzung

**Contra Backend:**
- Single-File-Charme geht verloren
- Hosting-Aufwand
- Single Point of Failure
- Mehr Wartung

**Empfehlung**: Mittelfristig in ein hybrides Modell migrieren:
- Daten in einer kleinen Datenbank (SQLite reicht!)
- Mini-Backend für API-Key-Proxy und Stats
- Frontends bleiben statisch und werden durch Backend gefüttert

### Sollte der MCP-Server SaaS werden?

Aktuell muss jede:r Nutzer:in den MCP-Server lokal installieren. Ein
hosted MCP-Server (z.B. unter `mcp.ub.uzh.ch`) wäre bequemer, hat aber:

- **Sicherheits-Implikationen**: Authentifizierung, Rate-Limiting
- **Verfügbarkeits-Verantwortung**: Wer pflegt die Server-Uptime?
- **MCP-Standard erst im Aufbau**: HTTP-basierte MCP-Server sind im
  Standard noch nicht final (Stand Juni 2026, prüfen!)

**Empfehlung**: Erst nach Standardfestlegung evaluieren.

## Wie man Beiträge priorisiert

Drei Achsen:

1. **Operative Notwendigkeit**: Was bricht, wenn wir es nicht machen?
   (Datensynchronisation, neue Verträge)
2. **Nutzer-Impact**: Wie vielen Forschenden hilft es?
   (Mehrsprachigkeit > Logos)
3. **Wartbarkeits-Schuld**: Was wird in 6 Monaten weh tun, wenn wir es nicht machen?
   (Master-JSON, Tests, CI)

## Weiter

→ [09 · Glossar](09-glossary.md)
