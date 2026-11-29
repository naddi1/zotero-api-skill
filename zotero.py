#!/usr/bin/env python3
"""Zotero-Web-API-Helfer für Claude-Skills.

Lädt API-Schlüssel und User-ID selbst und gibt den Schlüssel NIE aus.
Ausgabe ist immer JSON auf stdout.

Zugangsdaten (erste Quelle, die gefunden wird):
  1. Umgebungsvariablen ZOTERO_API_KEY und ZOTERO_USER_ID
  2. JSON-Datei aus der Umgebungsvariable ZOTERO_SECRETS
  3. ~/.secrets/secrets.json
  Schema der Datei: { "zotero": { "api_key": "…", "user_id": "1234567" } }

Aufrufe (Pfade relativ zu /users/<user_id>/):
  zotero.py test
  zotero.py get collections
  zotero.py get collections/<COLLECTION_KEY>/items/top --all
  zotero.py get items --param q=Bauhaus --param itemType=book
  zotero.py template book                    # leere Vorlage für einen Eintragstyp
  zotero.py post items < neue_eintraege.json # JSON-Liste (max. 50) von stdin
  zotero.py patch items/ABCD1234 --version 12 < aenderung.json
  zotero.py delete items/ABCD1234 --version 12
"""
import argparse, json, os, sys, urllib.error, urllib.parse, urllib.request, uuid

API = "https://api.zotero.org"
DEFAULT_SECRETS = os.path.join(os.path.expanduser("~"), ".secrets", "secrets.json")
KEY = None


def redact(s):
    return s.replace(KEY, "***") if KEY else s


def fail(msg, code=1):
    print(json.dumps({"error": redact(str(msg))}, ensure_ascii=False))
    sys.exit(code)


def load_cfg():
    key = os.environ.get("ZOTERO_API_KEY", "")
    uid = os.environ.get("ZOTERO_USER_ID", "")
    if key and uid:
        return key, uid
    path = os.environ.get("ZOTERO_SECRETS") or DEFAULT_SECRETS
    try:
        with open(path, encoding="utf-8") as f:
            z = json.load(f)["zotero"]
    except Exception as e:
        fail(f"Zugangsdaten nicht lesbar ({path}): {type(e).__name__}")
    key, uid = z.get("api_key", ""), str(z.get("user_id", ""))
    if not key or "HIER_" in key or not uid or "HIER_" in uid:
        fail("API-Schlüssel oder User-ID fehlt in der Zugangsdaten-Datei.")
    return key, uid


def request(method, url, body=None, version=None):
    h = {"Zotero-API-Key": KEY, "Zotero-API-Version": "3"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
        if method == "POST":
            h["Zotero-Write-Token"] = uuid.uuid4().hex
    if version is not None:
        h["If-Unmodified-Since-Version"] = str(version)
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return r.status, dict(r.headers), json.loads(raw) if raw.strip() else None
    except urllib.error.HTTPError as e:
        fail(f"HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
    except Exception as e:
        fail(f"{type(e).__name__}: {e}")


def build_url(base, path, params):
    q = urllib.parse.urlencode(params)
    return f"{base}/{path.lstrip('/')}" + (f"?{q}" if q else "")


def main():
    global KEY
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["test", "get", "template", "post", "patch", "put", "delete"])
    p.add_argument("path", nargs="?", default="")
    p.add_argument("--param", action="append", default=[], help="k=v, mehrfach möglich")
    p.add_argument("--all", action="store_true", help="bei get alle Seiten holen")
    p.add_argument("--version", type=int, help="für patch/put/delete")
    a = p.parse_args()

    KEY, uid = load_cfg()
    base = f"{API}/users/{uid}"
    params = dict(kv.split("=", 1) for kv in a.param)

    if a.cmd == "test":
        _, _, j = request("GET", f"{API}/keys/current")
        out = {"ok": str(j.get("userID")) == uid, "userID": j.get("userID"),
               "username": j.get("username"), "access": j.get("access")}
    elif a.cmd == "template":
        _, _, out = request("GET", build_url(API, "items/new", {"itemType": a.path or "book"}))
    elif a.cmd == "get":
        params.setdefault("format", "json")
        if a.all:
            params.setdefault("limit", "100")
            out, start = [], 0
            while True:
                params["start"] = str(start)
                _, hdr, j = request("GET", build_url(base, a.path, params))
                out.extend(j if isinstance(j, list) else [j])
                total = int(hdr.get("Total-Results", len(out)))
                start += int(params["limit"])
                if start >= total or not j:
                    break
        else:
            _, _, out = request("GET", build_url(base, a.path, params))
    else:
        body = None
        if a.cmd in ("post", "patch", "put"):
            body = json.load(sys.stdin)
        if a.cmd in ("patch", "put", "delete") and a.version is None:
            fail("--version ist für patch/put/delete nötig")
        status, _, j = request(a.cmd.upper(), build_url(base, a.path, params), body, a.version)
        out = {"status": status, "result": j}

    print(redact(json.dumps(out, ensure_ascii=False, indent=1)))


if __name__ == "__main__":
    main()
