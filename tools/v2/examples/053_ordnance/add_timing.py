import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["q_at"] = at(0, "सिर्फ़ पाँच", -0.1)
S[1]["m_at"] = at(1, "पंद्रह अक्टूबर", -0.3); S[1]["d_at"] = at(1, "पंद्रह अक्टूबर", 0.1)
S[1]["m_at"] = max(0.5, S[1]["d_at"] - 2.2)
S[2]["f_at"] = at(2, "और दो हज़ार पच्चीस", -0.2)
S[3]["big_at"] = 0.3; S[3]["b_at"] = [at(3, "बारह हज़ार", -0.2), at(3, "छब्बीस हज़ार", -0.2)]; S[3]["stamp_at"] = at(3, "और सितंबर", 0.2)
S[4]["a_at"] = at(4, "कंपनी बनने", 0.0); S[4]["b_at"] = at(4, "और दो हज़ार", -0.1); S[4]["x_at"] = at(4, "यानी छप्पन", -0.1); S[4]["r_at"] = at(4, "आज इनका", 0.1)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
