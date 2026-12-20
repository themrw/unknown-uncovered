import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["price_at"] = at(0, "पर असली", -0.1)
S[1]["c_at"] = [0.4, at(1, "लेकिन कुछ", -0.2)]; S[1]["stamp_at"] = at(1, "हालाँकि", 0.0)
S[2]["i_at"] = at(2, "मई दो हज़ार", -0.2); S[2]["p_at"] = at(2, "यानी पहले", -0.4); S[2]["g_at"] = at(2, "पूरे तेईस", -0.2)
S[3]["e_at"] = [0.4, at(3, "जुलाई", -0.2), at(3, "और फ़रवरी", -0.1)]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
