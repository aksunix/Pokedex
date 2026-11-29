import json, sys, requests
for code in sys.argv[1:]:
    d = requests.get(f"https://profiles.wooting.io/fetch-profile/{code}", headers={"User-Agent":"Mozilla/5.0"}, timeout=30).json()
    d = d.get("data", d)
    print("\n###", d.get("name"), "device", d.get("target"), "analog:", {k:v for k,v in d["analog"].items() if k!="perKeyRapidTrigger"})
    print("custom:", sorted((c["index"]["rowNr"], c["index"]["colNr"], c["value"]) for c in d["customActuations"]))
    print("perKeyRT:", d["analog"]["perKeyRapidTrigger"])
