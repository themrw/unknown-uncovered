import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["q_at"] = at(0, "ये महिलाएँ", -0.1)
S[1]["lbr_at"] = 0.3; S[1]["route_at"] = at(1, "और वहाँ", -0.2); S[1]["route_dur"] = 2.4; S[1]["c_at"] = [at(1, "और वहाँ", 1.0), at(1, "जिनकी", -0.1)]
S[2]["w_at"] = 0.3; S[2]["m_at"] = at(2, "और बाईस", -0.1); S[2]["y_at"] = at(2, "हर साल", -0.1)
S[3]["doc_at"] = 0.4; S[3]["stamp_at"] = at(3, "वो तो", -0.1)
S[4]["f_at"] = at(4, "और दो हज़ार सोलह", -0.1)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
