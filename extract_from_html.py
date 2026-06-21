#!/usr/bin/env python3
"""
Extrahiert die `publishers[]`-, `journalTitleDB`- und `pubNameMap`-Daten aus
einer OA_Decision_Tree-HTML-Datei und schreibt sie als JSON in das Daten-
Verzeichnis des MCP-Servers.

Verwendung:
    python tools/extract_from_html.py \\
        --html /pfad/zu/OA_Decision_Tree_UZH_xx.html \\
        --output data/oa_data.json
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def extract_data(html_path: Path) -> dict:
    """Liest HTML-Datei und extrahiert die drei JS-Strukturen mittels Node.js."""
    js_extractor = """
        const fs = require('fs');
        const html = fs.readFileSync(process.argv[1], 'utf8');
        const pub  = html.match(/const publishers = \\[([\\s\\S]*?)\\];/);
        const db   = html.match(/const journalTitleDB = ({[\\s\\S]*?});/);
        const map  = html.match(/const pubNameMap = ({[\\s\\S]*?});/);
        const publishers = new Function('return [' + pub[1] + ']')();
        const journalTitleDB = new Function('return ' + db[1])();
        const pubNameMap = new Function('return ' + map[1])();
        process.stdout.write(JSON.stringify({
            publishers, journalTitleDB, pubNameMap
        }));
    """
    result = subprocess.run(
        ["node", "-e", js_extractor, str(html_path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path,
                        help="Pfad zur OA_Decision_Tree-HTML-Datei")
    parser.add_argument("--output", required=True, type=Path,
                        help="Ziel-JSON-Datei (Default: data/oa_data.json)")
    args = parser.parse_args()

    if not args.html.is_file():
        sys.exit(f"❌ HTML-Datei nicht gefunden: {args.html}")

    print(f"📖 Lese HTML: {args.html}")
    data = extract_data(args.html)

    print(f"  ✓ {len(data['publishers'])} Publisher")
    print(f"  ✓ {sum(len(t) for t in data['journalTitleDB'].values())} Journal-Titel")
    print(f"  ✓ {len(data['pubNameMap'])} Namens-Mappings")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"💾 Geschrieben: {args.output} ({args.output.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
