import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["count_dur"] = at(0, "बिछा दिए", 0.0); S[0]["q_at"] = at(0, "वो देश कौन", -0.1)
S[1]["de_at"] = 0.2; S[1]["net_at"] = at(1, "भारत सरकार", -0.3); S[1]["net_dur"] = max(2.5, at(1, "जर्मनी के पूरे") - S[1]["net_at"]); S[1]["in_at"] = at(1, "जर्मनी के पूरे", -0.3)
S[2]["rows"][0][3] = at(2, "दो हज़ार चार", -0.2); S[2]["rows"][1][3] = at(2, "दो हज़ार उन्नीस", -0.2); S[2]["stamp_at"] = at(2, "यानी", -0.1)
S[3]["r_at"] = {"GB": at(3, "ब्रिटेन", -0.2), "RU": at(3, "रूस", -0.2), "JP": at(3, "जापान", -0.2), "CN": at(3, "चीन", -0.2), "CH": at(3, "स्विट्ज़रलैंड", -0.2), "IN": at(3, "भारत", -0.1)}
S[4]["rows"][0][3] = at(4, "दो हज़ार चौदह से पहले", -0.2); S[4]["rows"][1][3] = at(4, "जबकि", -0.2); S[4]["stamp_at"] = at(4, "सिर्फ़ ग्यारह", 0.0)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, {k: v for k, v in s.items() if k.endswith("_at") or k in ("rows", "count_dur")})
