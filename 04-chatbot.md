# 04 · Chatbot

Der **Chatbot** kombiniert die lokale Verlagsdatenbank mit dem **Claude
API**, um natürlichsprachliche Fragen sinnvoll zu beantworten.

📁 Verzeichnis: [`chatbot/`](../chatbot/)
🚀 Direkt öffnen: [`chatbot/index.html`](../chatbot/index.html)

## Konzept: Retrieval-Augmented Generation (RAG)

Bei jeder Frage wird zuerst lokal in der DB gesucht, dann werden die
Treffer als Kontext an das LLM gegeben. Das verbindet Verlässlichkeit
(Daten) mit Flexibilität (Sprache).

```
User-Frage
   ↓
JavaScript-Vorverarbeitung (buildContext):
   - Heuristik: erkennt Publisher-Namen ("Wiley", "Springer", …)
   - Wildcard-tolerante Journal-Titel-Suche
   - Aliase: "JACS" → ACS, "Nature" → Springer Nature, …
   ↓
API-Call zu Claude:
   - System Prompt: präzise, höfliche UB-Bibliothekarin (Sie-Form)
   - Context: gefundene Publisher + Journal-Treffer als JSON
   - User-Frage
   - Konversationshistorie (letzte 8 Turns)
   ↓
Response → Chat UI
   - Markdown → HTML
   - Status-Badges
   - Source-Tag auf UB-Seite
```

## Warum lokale Vorfilterung?

Die vollständige Titel-DB ist ~400 KB groß, zu viel für jeden API-Call.
Deshalb wird lokal vorgefiltert:

- Nur **relevante** Treffer (Publisher + max. 10 Titel) gehen an Claude
- Spart API-Tokens und Kosten erheblich
- Macht den Bot schneller (Suche im Browser ist ms-schnell)

## Claude-API-Integration

Der Chatbot ruft die Anthropic API direkt aus dem Browser auf:

```javascript
const response = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        model: "claude-sonnet-4-6",
        max_tokens: 1000,
        system: SYSTEM_PROMPT,
        messages: [
            ...recentHistory,  // letzte 8 Turns
            { role: 'user', content: userContent }
        ]
    })
});

const data = await response.json();
const text = data.content
    .filter(b => b.type === "text")
    .map(b => b.text)
    .join("\n");
```

### API-Key-Handling

| Hosting | API-Key |
|---------|---------|
| **Claude.ai Artifact** | Automatisch verwaltet – kein Setup |
| **UB-Server** | Backend-Proxy nötig – Key NIE im Frontend! |
| **Lokaler Test** | Im Browser muss Origin auf api.anthropic.com erlaubt sein |

> ⚠️ **Achtung**: Beim Hosting außerhalb von Claude.ai muss ein
> Backend-Proxy zwischen Browser und Anthropic-API geschaltet werden.
> Andernfalls könnten Dritte den API-Key aus dem Frontend extrahieren
> und Kosten verursachen. Beispiel für einen einfachen Node.js-Proxy
> siehe [hier](#beispiel-backend-proxy).

## System Prompt

Der System Prompt definiert Rolle, Stil und Antwortstruktur. Auszug:

```
Du bist ein präziser, höflicher Support-Assistent für Angehörige
der Universität Zürich (UZH), die Fragen zur Übernahme von
Open-Access-Artikelgebühren (APCs) durch die UZH haben.

ROLLE & STIL:
- Antworten auf Deutsch, kurz und nutzerzentriert (max. 5-8 Sätze)
- Siezen (nicht du-zen)
- Konkrete Antworten, keine Allgemeinplätze
- Bei Unsicherheit: Quellenhinweis statt zu raten

WISSENSBASIS:
Du erhältst zu jeder Anfrage einen JSON-Kontext mit:
- matchedPublishers: Verlage aus der Frage, mit allen Vertragsdetails
- matchedJournals: Konkrete Journal-Titel aus der DB
- allPublishers: Kompakte Übersicht (Fallback)

NUTZE diese Daten als Wahrheit. Erfinde nichts.

ANTWORT-STRUKTUR:
1. Direkte Antwort: "Ja, die UZH übernimmt..." oder "Nein, für..."
2. Begründung mit Vertragsdetails (Verlag, Zeitraum, Kontingent)
3. Wichtige Bedingungen (Corresponding Author, Acceptance Date)
4. Alternative bei No-Deal (Grüner Weg via ZORA)
5. Quellenhinweis am Ende, wenn relevant
```

Der vollständige Prompt steht direkt im JavaScript des Chatbots in der
Konstante `SYSTEM_PROMPT`. Änderungen an Stil, Tonalität oder Format
passieren dort.

## Heuristiken für Publisher-/Journal-Erkennung

### Direkte Namens-Erkennung

```javascript
const GENERIC_TOKENS = new Set([
    'open', 'journal', 'university', 'press', 'science', 'royal',
    'american', 'european', 'international', 'national',
    'the', 'society', 'cell', 'nature'
]);

for (const p of PUBLISHERS) {
    const fullName = p.name.toLowerCase();
    const firstToken = fullName.split(/[\s(]/)[0];
    const variants = [fullName, fullName.replace(/[()&]/g, '').trim()];
    // Nur erstes Token hinzufügen, wenn nicht generisch
    if (firstToken.length > 3 && !GENERIC_TOKENS.has(firstToken)) {
        variants.push(firstToken);
    }
    if (variants.some(v => v.length > 3 && q.includes(v))) {
        matched.push(p);
    }
}
```

Der Generic-Filter verhindert False-Positives: ohne ihn würde z.B. die
Query *"OA Access für Wiley?"* den Verlag **Open Library of Humanities**
matchen, nur weil "Open" als erstes Wort drinsteht.

### Aliase

```javascript
const aliases = {
    'nature': 'Springer Nature',
    'bmc': 'Springer Nature',
    'biomed central': 'Springer Nature',
    'palgrave': 'Springer Nature',
    'jacs': 'American Chemical Society (ACS)',
    't&f': 'Taylor & Francis',
    'geopolitics': 'Taylor & Francis',  // gezielter Journal-Alias
    'plos one': 'PLOS',
    'thieme': null,  // explizit kein Vertrag
    'wolters kluwer': null
};
```

## UI-Features

| Feature | Beschreibung |
|---------|-------------|
| **Chat-Bubbles** | Aufeinanderfolgende Messages im Material/iMessage-Stil |
| **Avatare** | 🎓 für Bot, 👤 für User |
| **Typing-Indicator** | Drei animierte Punkte während API-Aufruf |
| **Suggestion-Chips** | 4 vorgeschlagene Beispielfragen beim Start |
| **Source-Tags** | Verlinkt auf UB-Originalmeldung bei jedem Result |
| **Markdown-Rendering** | **Fett**, `Code`, Listen, Links |
| **Status-Badges** | `[ok]aktiv[/ok]`, `[warn]Vorsicht[/warn]`, `[bad]No-Deal[/bad]` |
| **Auto-Resize** | Textarea wächst mit der Eingabe |
| **Mobile-tauglich** | Responsive Layout für Smartphones |

## Konversations-Gedächtnis

Die letzten 8 Turns werden bei jedem API-Aufruf mitgeschickt. Das
ermöglicht Follow-up-Fragen:

```
User: Übernimmt die UZH die APC bei Genes & Development?
Bot:  Ja, CSHL Press hat eine Institutional Membership ...
User: Und welche Artikeltypen sind abgedeckt?  ← Follow-up!
Bot:  Im Rahmen der CSHL-Vereinbarung sind ... gedeckt.
```

Bei längeren Konversationen rotiert die Historie heraus, um das Token-Limit
zu wahren.

## Beispiel: Backend-Proxy

Für Production-Hosting unter UB-Domain. Minimaler Express-Proxy:

```javascript
// proxy-server.js (Node.js)
const express = require('express');
const app = express();
app.use(express.json());

// CORS für UB-Domain
app.use((req, res, next) => {
    res.header('Access-Control-Allow-Origin', 'https://www.ub.uzh.ch');
    res.header('Access-Control-Allow-Methods', 'POST, OPTIONS');
    res.header('Access-Control-Allow-Headers', 'Content-Type');
    if (req.method === 'OPTIONS') return res.sendStatus(200);
    next();
});

app.post('/api/chat', async (req, res) => {
    try {
        const response = await fetch('https://api.anthropic.com/v1/messages', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'x-api-key': process.env.ANTHROPIC_API_KEY,
                'anthropic-version': '2023-06-01',
            },
            body: JSON.stringify(req.body),
        });
        const data = await response.json();
        res.json(data);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

app.listen(3000);
```

Im Chatbot-HTML dann den `fetch`-URL ändern:

```javascript
// Statt:
const response = await fetch("https://api.anthropic.com/v1/messages", ...);
// Eigene Proxy-URL:
const response = await fetch("https://ub.uzh.ch/api/oa-chat", ...);
```

## Deployment-Optionen

| Variante | Setup | API-Key |
|----------|-------|---------|
| Claude.ai-Artifact | Datei dort hochladen | Auto |
| Lokal | Doppelklick auf `index.html` | Browser-Origin-Konfig |
| iframe in UB-Webseite | `<iframe src=".../chatbot.html">` | Backend-Proxy |
| Standalone-Hosting | Statisches Hosting + Backend-Proxy | Backend-Proxy |

## Weiter

→ [05 · MCP-Server](05-mcp-server.md)
