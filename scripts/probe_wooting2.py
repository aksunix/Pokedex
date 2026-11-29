import re, sys, requests
code = sys.argv[1]
r = requests.get(f"https://profiles.wooting.io/profile/{code}", headers={"User-Agent":"Mozilla/5.0"}, timeout=30)
h = r.text
print(len(h))
body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
print("TEXTO:", txt[:2500])
for kw in ("actuation", "rapid", "Rapid", "mm", "deadzone", "json", "download", "wire:snapshot", "x-data", "data-"):
    for m in list(re.finditer(kw, h))[:4]:
        print(f"\n[{kw}]", re.sub(r"\s+", " ", h[max(0,m.start()-150):m.end()+250]))
print("\nLINKS:", sorted(set(re.findall(r'href="([^"]*(?:download|export|json|api)[^"]*)"', h)))[:20])
