import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[1]["c_at"] = [at(1, "तीन दिन", -0.3), at(1, "गुप्त", -0.4), at(1, "पर ये नियम", -0.1)]
S[2]["z40_at"] = at(2, "चालीस", -0.3); S[2]["z75_at"] = at(2, "पचहत्तर", -0.3)
S[3]["z10_at"] = at(3, "दस किलोमीटर", -0.3)
S[4]["q_at"] = at(4, "डॉन", -0.2); S[4]["claim_at"] = round(durs[4] - 2.6, 2)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
print([{k: v for k, v in s.items() if k.endswith("_at")} for s in S])
