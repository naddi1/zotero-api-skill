# zotero-api-skill – Zotero-Zugriff für Claude

Ein [Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview), mit dem Claude Quellen in deiner Zotero-Bibliothek suchen, lesen, anlegen und ändern kann – über die [Zotero Web API v3](https://www.zotero.org/support/dev/web_api/v3/start).

Der API-Schlüssel bleibt dabei auf deinem Rechner: Das mitgelieferte Skript lädt ihn selbst, Claude bekommt ihn nie zu sehen.

## Inhalt

```
zotero-api-skill/
├── SKILL.md              # Anleitung für Claude
├── secrets.example.json  # Vorlage für die Zugangsdaten
└── scripts/
    └── zotero.py         # Helferskript (nur Python-Standardbibliothek)
```

## Einrichtung

1. **API-Schlüssel anlegen:** Unter [zotero.org/settings/keys](https://www.zotero.org/settings/keys) einen neuen Schlüssel erstellen (für Schreibzugriff „Allow write access“ aktivieren). Auf derselben Seite steht auch deine **User-ID** („Your userID for use in API calls“).
2. **Zugangsdaten hinterlegen** – außerhalb des Skill-Ordners, z. B.:
   ```bash
   mkdir -p ~/.secrets && chmod 700 ~/.secrets
   cp zotero-api-skill/secrets.example.json ~/.secrets/secrets.json
   chmod 600 ~/.secrets/secrets.json
   # Datei öffnen und api_key / user_id eintragen
   ```
   Alternativ die Umgebungsvariablen `ZOTERO_API_KEY` und `ZOTERO_USER_ID` setzen oder mit `ZOTERO_SECRETS` auf eine andere Datei zeigen.
3. **Skill installieren:**
   - *Claude-App (claude.ai / Desktop):* Den Ordner `zotero-api-skill` als ZIP packen und unter **Einstellungen → Fähigkeiten → Skills** hochladen.
   - *Claude Code:* Den Ordner nach `~/.claude/skills/zotero-api-skill` kopieren.
4. **Testen:**
   ```bash
   python3 zotero-api-skill/scripts/zotero.py test
   ```
   Erwartet: `"ok": true`.

## Hinweis

Das Skript braucht Netzwerkzugriff auf `api.zotero.org` und muss dort laufen, wo auch die Zugangsdaten liegen. Lege `secrets.json` niemals in den Skill-Ordner oder in ein Git-Repository.

## Lizenz

MIT – siehe [LICENSE](LICENSE).
