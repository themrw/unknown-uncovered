import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["f_at"] = [at(0, "पिछले दस", -0.2), at(0, "आइए", -0.2), at(0, "कहाँ", -0.2)]
S[1]["c_at"] = [at(1, "सत्तर", -0.3), at(1, "अब ये", -0.2), at(1, "चालीस", -0.3)]; S[1]["why_at"] = at(1, "हालाँकि", -0.2)
S[2]["l_at"] = [at(2, "फ़्रांस", -0.2), at(2, "इज़राइल", -0.3), at(2, "क्योंकि", -0.3)]
S[3]["flag_at"] = at(3, "पाकिस्तान", -0.1)
S[3]["c_at"] = [at(3, "तिहत्तर", -0.3), at(3, "अस्सी", -0.3), at(3, "छियासठ", -0.3)]; S[3]["why_at"] = at(3, "यानी", -0.2)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print([{k: v for k, v in s.items() if k.endswith("_at")} for s in S])
