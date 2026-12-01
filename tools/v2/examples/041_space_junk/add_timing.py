import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["q_at"] = at(0, "किसकी", -0.3)
S[1]["i_at"] = [at(1, "चीन", -0.1), at(1, "रूस", -0.1), at(1, "अमेरिका", -0.1), at(1, "सिर्फ़", -0.1)]; S[1]["note_at"] = at(1, "इनमें", -0.2)
S[2]["tally_at"] = at(2, "अठारह", -0.3); S[2]["move_at"] = at(2, "रास्ता", -0.4); S[2]["lane_at"] = at(2, "ठीक वैसे", -0.2)
S[3]["c_at"] = [at(3, "पाँच सेंटी", -0.3), at(3, "पंद्रह", -0.3)]
S[4]["count_at"] = at(4, "दो हज़ार चौदह", 0.0); S[4]["inv_at"] = at(4, "आज", 0.0)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print([{k: v for k, v in s.items() if k.endswith("_at")} for s in S])
