---
name: zotero-api-skill
description: Verwenden, wenn Quellen in der eigenen Zotero-Bibliothek gelesen, gesucht, angelegt, geprüft oder zitiert werden sollen – über das mitgelieferte Skript scripts/zotero.py, das den API-Schlüssel selbst lädt; den Schlüssel nie erfragen oder auslesen.
---

# Zotero-Zugriff

Dieser Skill greift über die Zotero Web API v3 auf die Bibliothek der Nutzerin bzw. des Nutzers zu. Alle Zugriffe laufen über `scripts/zotero.py` in diesem Skill-Ordner.

## Grundsatz

Das Skript lädt API-Schlüssel und User-ID selbst und gibt den Schlüssel nie aus. Du als Modell liest die Zugangsdaten **nie** (kein `cat`, kein `json.load` in eigenem Code, keine Ausgabe von `ZOTERO_API_KEY`) und fragst nie nach dem Schlüssel.

Das Skript sucht die Zugangsdaten in dieser Reihenfolge:

1. Umgebungsvariablen `ZOTERO_API_KEY` und `ZOTERO_USER_ID`
2. JSON-Datei, auf die `ZOTERO_SECRETS` zeigt
3. `~/.secrets/secrets.json`

## Aufrufe

```bash
Z="python3 <Pfad-zu-diesem-Skill>/scripts/zotero.py"
$Z test                                              # Verbindung prüfen → "ok": true
$Z get collections                                   # Sammlungen
$Z get collections/<COLLECTION_KEY>/items/top --all  # alle Einträge einer Sammlung
$Z get items --param q=Bauhaus --param itemType=book # Suche
$Z template book                                     # leere Vorlage für einen Eintragstyp
$Z post items < neu.json                             # JSON-Liste (max. 50 Einträge) anlegen
$Z patch items/ABCD1234 --version 12 < aenderung.json
$Z delete items/ABCD1234 --version 12
```

- Pfade sind relativ zu `/users/<user_id>/` der Zotero Web API v3.
- `--param k=v` beliebig oft; `--all` holt bei `get` alle Seiten.
- `patch`/`put`/`delete` brauchen `--version` (das `version`-Feld des Eintrags).
- JSON für `post`/`patch` in eine temporäre Datei außerhalb des Zugangsdaten-Ordners schreiben und per `<` übergeben.
- Fehler kommen als `{"error": "…"}` zurück; ein eventuell enthaltener Schlüssel ist geschwärzt.

## Regeln

- Fehlen die Zugangsdaten oder schlägt `test` fehl: Bescheid geben und auf die README verweisen; nicht nach dem Schlüssel fragen.
- Den Schlüssel nie in Chat, Dateien, Notizen oder Commits schreiben.
- Das Skript und die Zugangsdaten nicht verändern, außer die Nutzerin bzw. der Nutzer bittet ausdrücklich darum.
- Vor dem Anlegen neuer Einträge mit dem Bestand der Zielsammlung abgleichen und nur neue Quellen eintragen.
- Löschen (`delete`) nur nach ausdrücklicher Bestätigung.
