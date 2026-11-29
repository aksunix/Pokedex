import re, sys, requests
code = sys.argv[1]
H={"User-Agent":"Mozilla/5.0"}
h = requests.get(f"https://profiles.wooting.io/profile/{code}", headers=H, timeout=30).text
for m in re.finditer(r"loadLayout\([^)]*\)", h):
    print("CALL:", m.group(0)[:300])
for m in list(re.finditer(r"(?:fetch|\.get|\.post|url:)\s*\(?\s*[`'\"]([^`'\"]{3,120})", h))[:30]:
    print("URL:", m.group(1))
for m in list(re.finditer(r"(?:/|\.)(layout|analog|actuation|profile-data|json)[A-Za-z/_.-]{0,60}", h))[:30]:
    print("HINT:", m.group(0))
js = re.findall(r'src="(https://wootabase\.com/build/assets/[^"]+\.js)"', h)
print("JS:", js)
for u in set(js):
    t = requests.get(u, headers=H, timeout=30).text
    for m in list(re.finditer(r"loadLayout|[`'\"]/(?:[a-z-]+/)*(?:layout|json|profile)[^`'\"]{0,60}", t))[:25]:
        print("APPJS:", re.sub(r"\s+"," ",t[max(0,m.start()-120):m.end()+200]))
print("GUID-ish in page:", re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", h)[:5])
for path in ("/profile/%s/json","/profile/%s/data","/profile/%s/download","/profile/%s/layout","/api/profile/%s"):
    for base in ("https://profiles.wooting.io","https://wootabase.com"):
        r = requests.get(base+path%code, headers=H, timeout=20)
        print(r.status_code, base+path%code, r.headers.get("content-type"), r.text[:200].replace("\n"," "))
