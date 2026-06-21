# 09 · Glossar

## Open-Access-Begriffe

| Begriff | Bedeutung |
|---------|-----------|
| **APC** | *Article Processing Charge* – Gebühr, die ein OA-Verlag pro publiziertem Artikel verlangt |
| **Gold OA** | Sofortige, freie Online-Verfügbarkeit beim Verlag, meist gegen APC |
| **Grüner Weg** | Self-Archiving in einem Repositorium (an der UZH: ZORA), kostenlos |
| **Hybrid OA** | Subskriptions-Journal mit Option, einzelne Artikel gegen APC frei zu schalten. Meist durch Read & Publish abgedeckt |
| **Diamond OA** | OA ohne APC für Autor:innen und ohne Abo-Kosten für Leser:innen (z.B. Platinum-OA-Zeitschriften) |
| **Read & Publish (R&P)** | Transformations-Vertrag: Institution zahlt Pauschale, Forschende lesen subskribierte Inhalte und publizieren OA ohne separate APC |
| **Institutional Membership** | Institution zahlt Jahresbeitrag an OA-Verlag, dafür publizieren Mitglieder ohne APC. Häufig bei kleineren OA-Verlagen |
| **CC-BY** | Creative-Commons-Namensnennungs-Lizenz, Standard für Plan-S-konforme OA-Publikationen |
| **Embargo** | Sperrfrist bei der Self-Archiving (z.B. 12 Monate nach Erscheinen darf die akzeptierte Version öffentlich gemacht werden) |
| **Pre-print** | Manuskript vor Peer Review |
| **Post-print / AAM** | *Author Accepted Manuscript* – akzeptierte Version nach Peer Review, vor Verlags-Layout |
| **VoR** | *Version of Record* – publizierte Verlagsversion |
| **Predatory Publishing** | Pseudo-OA-Verlage ohne ordentliches Peer Review (siehe DOAJ als Filter) |

## Funder & Policy

| Begriff | Bedeutung |
|---------|-----------|
| **Plan S** | Initiative europäischer Forschungsförderer für sofortige OA-Pflicht. Seit 2021 in Kraft |
| **cOAlition S** | Koalition der Forschungsförderer hinter Plan S |
| **SNF** | Schweizerischer Nationalfonds – fordert Plan-S-Compliance |
| **ERC** | European Research Council – fordert Plan-S-Compliance |
| **Horizon Europe** | EU-Rahmenprogramm (2021–2027) – OA-Pflicht mit CC-BY |
| **Horizon 2020** | EU-Vorgänger-Programm – OA-Pflicht ohne CC-BY-Anforderung |
| **Rights Retention Strategy** | Plan-S-Strategie: Autor:innen behalten Verlagsrechte, ermöglicht Self-Archiving |
| **ChronosHub** | SNF-Tool zur APC-Einreichung und Verwaltung |

## UZH-spezifisch

| Begriff | Bedeutung |
|---------|-----------|
| **UB** | Universitätsbibliothek Zürich |
| **ZB** | Zentralbibliothek Zürich (eigenständig, aber kooperiert mit UB) |
| **ZORA** | *Zurich Open Repository and Archive* – das Repositorium der UZH |
| **JDB** | *Journal Database* der UZH (alte Bezeichnung; Daten heute in ZORA) |
| **Open Science Services** | Team der UB Zürich, das OA-Verträge und ZORA betreut |
| **Corresponding Author** | Verantwortliche:r Autor:in (für UZH-R&P i.d.R. UZH-affiliiert nötig) |
| **Acceptance Date** | Datum der Annahme zur Publikation (relevant für Vertragslaufzeit, nicht Submission!) |
| **No-Deal** | Verlag ohne gültigen UZH-Vertrag – APCs werden nicht übernommen |
| **swissuniversities** | Verband der Schweizer Hochschulen, führt nationale Verlagsverhandlungen |
| **Konsortium** | Konsortium der Schweizer Hochschulbibliotheken – schließt Verträge ab |

## Technische Begriffe

| Begriff | Bedeutung |
|---------|-----------|
| **MCP** | *Model Context Protocol* – offener Standard für LLM-Tool-Integration (Anthropic, 2024) |
| **FastMCP** | Python-Bibliothek für schnelle Entwicklung von MCP-Servern |
| **STDIO** | *Standard Input/Output* – Kommunikationskanal zwischen MCP-Client und -Server |
| **RAG** | *Retrieval-Augmented Generation* – LLM-Antworten mit externer Datenquelle anreichern |
| **JSON** | *JavaScript Object Notation* – Daten-Austauschformat |
| **CORS** | *Cross-Origin Resource Sharing* – Browser-Sicherheitsmechanismus |
| **API-Key** | Authentifizierungs-Token für API-Aufrufe (geheim halten!) |
| **CI/CD** | *Continuous Integration / Deployment* – automatische Tests bei jedem Commit |
| **Single-File** | Eine einzige Datei mit allem (HTML, CSS, JS) – kein Build-Tool nötig |
| **Wildcard** | Platzhalter (`*`) in Suchanfragen für „beliebige Zeichen" |
| **Substring** | Teil einer Zeichenkette (z.B. "ene" ist Substring von "Genes") |
| **Heuristik** | Regel-basierter Schätz-Algorithmus (vs. exakte Erkennung) |

## Suchbegriffe & Aliase

Häufig genutzte Verlags-Aliase im Chatbot/MCP:

| Alias | Verlag |
|-------|--------|
| `nature` | Springer Nature |
| `bmc`, `biomed central` | Springer Nature (BMC ist ein Imprint) |
| `palgrave` | Springer Nature (Palgrave Macmillan) |
| `jacs` | American Chemical Society (Journal of the American Chemical Society) |
| `acs` | American Chemical Society |
| `t&f`, `routledge` | Taylor & Francis |
| `rsc` | Royal Society of Chemistry |
| `iop` | IOP Publishing (Institute of Physics) |
| `aip` | AIP Publishing (American Institute of Physics) |
| `bmj` | BMJ (British Medical Journal) |
| `lippincott`, `wolters kluwer` | Lippincott Williams & Wilkins |
| `cell press`, `lancet` | Elsevier |
| `cshl` | Cold Spring Harbor Laboratory Press |

## Status-Werte im Datenmodell

| Status | Visualisierung | Bedeutung |
|--------|---------------|-----------|
| `active` | ✓ Grünes Badge | Read-&-Publish-Vertrag aktiv |
| `gold-oa` | ★ Goldenes Badge | Gold-OA-Vereinbarung oder Institutional Membership |
| `no-deal` | ⚠ Rotes Badge | Kein Vertrag, APCs nicht übernommen |
| `pending` | ⏳ Gelbes Badge | In Verhandlung |

## Weiter

→ [Zurück zur Übersicht](../README.md)
