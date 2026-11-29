import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["f_at"] = [at(0, "रिकॉर्ड", -0.2), at(0, "कौन-कौन", -0.3), at(0, "सबसे बड़ा", -0.2)]
S[1]["c_at"] = [at(1, "छह सौ", -0.4), at(1, "बारह साल", -0.3), at(1, "तिरसठ", -0.4)]; S[1]["why_at"] = at(1, "छप्पन", -0.2)
S[2]["l_at"] = [at(2, "सरकारी", 0.0), at(2, "प्राइवेट", -0.3), at(2, "ख़रीदार हैं", -0.3)]; S[2]["q_at"] = at(2, "पर इनमें", -0.1)
S[3]["c_at"] = [at(3, "फ़्रांस", -0.1), at(3, "आर्मेनिया", -0.3), at(3, "अमेरिका!", -0.25)]; S[3]["flag_at"] = S[3]["c_at"][2]; S[3]["why_at"] = at(3, "विमानों", -0.3)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print([{k: v for k, v in s.items() if k.endswith("_at")} for s in S])
