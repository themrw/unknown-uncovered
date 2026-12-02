import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[1]["b_at"] = [at(1, "जर्मनी", -0.1), at(1, "फ़्रांस", -0.1), at(1, "जापान", -0.1), at(1, "कनाडा", -0.1), at(1, "कोरिया", -0.1)]
S[1]["t_at"] = [at(1, "अमेरिका", -0.1), at(1, "चीन", -0.1), at(1, "सिंगापुर", -0.1), at(1, "यानी", 0.0)]
S[1]["reveal_at"] = at(1, "चौथे", -0.2)
S[2]["u_at"] = 0.2; S[2]["c_at"] = at(2, "टैलेंट", -0.3)
S[3]["g_at"] = 0.2; S[3]["h_at"] = at(3, "सिर्फ़ एक", -0.3); S[3]["note_at"] = at(3, "रिपोर्ट", -0.2)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print([{k: v for k, v in s.items() if k.endswith("_at")} for s in S])
