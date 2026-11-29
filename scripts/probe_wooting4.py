import json, sys, requests
code = sys.argv[1]
r = requests.get(f"https://profiles.wooting.io/fetch-profile/{code}", headers={"User-Agent":"Mozilla/5.0"}, timeout=30)
print(r.status_code, r.headers.get("content-type"), len(r.text))
try:
    d = json.loads(r.text)
except Exception:
    print(r.text[:1500]); sys.exit()
d = d.get("data", d) if isinstance(d, dict) else d
def walk(o, p="", depth=0):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                print("  "*depth + f"{k}: {type(v).__name__}({len(v)})")
                if depth < 3: walk(v, p+"/"+k, depth+1)
            else:
                print("  "*depth + f"{k}: {str(v)[:80]}")
    elif isinstance(o, list) and o:
        print("  "*depth + "[0]:"); walk(o[0], p, depth+1)
walk(d)
