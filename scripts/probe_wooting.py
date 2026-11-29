#!/usr/bin/env python3
"""Teste: descobre se da para ler um perfil Wooting (codigo do Wootility) por HTTP."""
import re, sys, requests
CODE = sys.argv[1] if len(sys.argv) > 1 else "1bd596e9066fbd984d1c0e089a97b0b3d3ba"
H = {"User-Agent": "Mozilla/5.0 (probe de pesquisa)"}

def show(url, **kw):
    try:
        r = requests.get(url, headers=H, timeout=20, **kw)
        print(f"\n== {r.status_code} {url} [{r.headers.get('content-type','')}] {len(r.text)} bytes")
        return r
    except Exception as e:
        print(f"\n== ERRO {url}: {e}")

home = show("https://profiles.wooting.io/")
js = []
if home is not None:
    print(home.text[:600].replace("\n", " "))
    js = re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', home.text)
    print("scripts:", js[:10])
apis = set()
for s in js[:12]:
    u = s if s.startswith("http") else "https://profiles.wooting.io" + (s if s.startswith("/") else "/" + s)
    r = show(u)
    if r is not None and r.ok:
        for m in re.findall(r'https?://[a-z0-9.-]*wooting[a-z0-9.-]*/[A-Za-z0-9_./{}$-]*', r.text):
            apis.add(m)
        for m in re.findall(r'["\'`](/(?:api|v\d)/[A-Za-z0-9_./{}$-]*)', r.text):
            apis.add(m)
print("\nEndpoints encontrados nos scripts:")
for a in sorted(apis)[:60]:
    print("  ", a)

cands = [
 f"https://profiles.wooting.io/profile/{CODE}", f"https://profiles.wooting.io/p/{CODE}",
 f"https://profiles.wooting.io/api/profiles/{CODE}", f"https://api.wooting.io/profiles/{CODE}",
 f"https://api.wooting.io/v1/profiles/{CODE}", f"https://wootility.io/?profile={CODE}",
 f"https://wootility.io/profile/{CODE}", f"https://profiles.wooting.io/search/All?q=twistzz",
]
for u in cands:
    r = show(u)
    if r is not None and r.ok:
        print(r.text[:800].replace("\n", " "))
