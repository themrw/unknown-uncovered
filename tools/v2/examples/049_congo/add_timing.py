import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["stop_at"] = at(0, "पूरे संयुक्त", -0.2); S[0]["quote_at"] = at(0, "एक अमेरिकी", -0.2); S[0]["q_at"] = at(0, "तो इस जेट", -0.1)
S[1]["c_at"] = [at(1, "बेल्जियम", -0.2), at(1, "कटांगा प्रांत", -0.2), at(1, "लेकिन कटांगा", -0.1)]; S[1]["kat_at"] = at(1, "कटांगा प्रांत", -0.2); S[1]["jet_at"] = at(1, "लेकिन कटांगा", 0.0)
S[2]["route_at"] = at(2, "नौ अक्टूबर", -0.2); S[2]["route_dur"] = 4.5; S[2]["c_at"] = [at(2, "छह कैनबरा", -0.2)]
S[3]["strike_at"] = at(3, "भारतीय कैनबरा", -0.3); S[3]["c_at"] = [at(3, "एक रिसर्च", -0.2)]
S[4]["hit_at"] = 1.0; S[4]["dummy_at"] = at(4, "लेकिन बाद", 0.3); S[4]["real_at"] = at(4, "असली जेट", -0.2)
S[5]["c_at"] = [at(5, "वो कटांगा", -0.2), at(5, "और उन्नीस", -0.2)]; S[5]["why_at"] = at(5, "और उन्नीस", 1.0)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
