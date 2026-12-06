#!/usr/bin/env python3
"""Backup das CFGs publicas do CyberShoke de cada jogador do site.

Baixa https://cybershoke.net/api/api/v1/user/download/cfg/<SteamID64> (o mesmo link do botao CFG)
e grava em backup/cybershoke-cfg/<steamid>.<ext>, mais backup/cybershoke-cfg/index.json
(nome, data, tamanho e hash). So reescreve o arquivo se o conteudo mudou.
Educado: 1 requisicao a cada --delay segundos, para ao receber 403/429, incremental (--refresh-days).
Roda no GitHub Actions (o CyberShoke nao abre em todos os ambientes).
"""
import argparse, datetime as dt, hashlib, json, os, re, sys, time
import requests

URL = "https://cybershoke.net/api/api/v1/user/download/cfg/"
UA = "pokedex-cfg-backup/1.0 (backup pessoal; 1 req a cada poucos segundos)"


def ext_for(r):
    cd = r.headers.get("content-disposition", "")
    m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)', cd, re.I)
    if m:
        e = os.path.splitext(m.group(1))[1].lower()
        if re.fullmatch(r"\.[a-z0-9]{1,5}", e):
            return e
    ct = r.headers.get("content-type", "").lower()
    if "zip" in ct:
        return ".zip"
    if "json" in ct:
        return ".json"
    return ".cfg"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pro", default="data/pro-settings.json")
    ap.add_argument("--out", default="backup/cybershoke-cfg")
    ap.add_argument("--max", type=int, default=1100)
    ap.add_argument("--delay", type=float, default=2.0)
    ap.add_argument("--refresh-days", type=int, default=3)
    ap.add_argument("--nocfg-days", type=int, default=15, help="intervalo para jogadores sem CFG publica")
    a = ap.parse_args()

    with open(a.pro, encoding="utf-8") as f:
        pro = json.load(f)
    url_to_name = {e.get("url"): e.get("name") for e in pro.get("names", {}).values()}
    players = {sid: (e.get("name") or url_to_name.get(e.get("url")) or sid)
               for sid, e in pro.get("players", {}).items() if re.fullmatch(r"\d{17}", sid)}

    os.makedirs(a.out, exist_ok=True)
    idx_path = os.path.join(a.out, "index.json")
    index = {}
    if os.path.exists(idx_path):
        with open(idx_path, encoding="utf-8") as f:
            index = json.load(f)

    today = dt.date.today()

    def stale(sid):
        e = index.get(sid) or {}
        d = e.get("checked")
        if d is None:
            return True
        # quem nao tem CFG publica muda raramente: confere com menos frequencia
        limite = a.refresh_days if e.get("has_cfg") else a.nocfg_days
        return (today - dt.date.fromisoformat(d)).days >= limite

    todo = sorted((s for s in players if stale(s)), key=lambda s: (index.get(s) or {}).get("checked", ""))[: a.max]
    print(f"{len(players)} jogadores com SteamID; {len(todo)} para baixar agora")
    s = requests.Session()
    s.headers.update({"User-Agent": UA})
    saved = changed = missing = errors = refused = unchanged = 0
    for sid in todo:
        time.sleep(a.delay)
        try:
            old = index.get(sid) or {}
            cond = {}
            if old.get("etag"):
                cond["If-None-Match"] = old["etag"]
            if old.get("last_modified"):
                cond["If-Modified-Since"] = old["last_modified"]
            r = s.get(URL + sid, headers=cond, timeout=30)
        except requests.RequestException as e:
            print("erro (pulando):", players[sid], e)
            errors += 1
            if errors >= 10:
                break
            continue
        if r.status_code == 429:
            print("429, parando por hoje")
            break
        entry = index.setdefault(sid, {})
        entry.update({"name": players[sid], "checked": today.isoformat()})
        if r.status_code == 304:  # o site confirmou que nao mudou: nada para baixar nem gravar
            unchanged += 1
            refused = 0
            continue
        if r.status_code in (403, 404) or not r.content:
            missing += 1  # jogador sem CFG publica no CyberShoke (403/404); so para se vierem muitos seguidos
            entry["has_cfg"] = False
            refused += 1
            if refused >= 25:
                print("25 recusas seguidas: o site parece estar bloqueando, parando")
                break
            continue
        refused = 0
        if not r.ok:
            print("HTTP", r.status_code, players[sid])
            errors += 1
            continue
        errors = 0
        digest = hashlib.sha256(r.content).hexdigest()
        ext = ext_for(r)
        fname = sid + ext
        if entry.get("sha256") != digest:
            with open(os.path.join(a.out, fname), "wb") as fh:
                fh.write(r.content)
            entry.update({"sha256": digest, "updated": today.isoformat()})
            changed += 1
        entry.update({"file": fname, "size": len(r.content), "has_cfg": True})
        for hk, ek in (("etag", "etag"), ("last-modified", "last_modified")):
            if r.headers.get(hk):
                entry[ek] = r.headers[hk]
        saved += 1

    with open(idx_path, "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"baixadas: {saved} | novas ou alteradas: {changed} | sem mudanca (304): {unchanged} | sem CFG: {missing} | erros: {errors}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
