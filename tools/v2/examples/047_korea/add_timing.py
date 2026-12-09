import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["pow_at"] = at(0, "हज़ारों", -0.2); S[0]["sides_at"] = at(0, "अमेरिका", -0.2); S[0]["q_at"] = at(0, "तो इन", -0.1)
S[1]["route_at"] = at(1, "भारत के क़रीब", -0.3); S[1]["route_dur"] = 3.5; S[1]["c_at"] = [at(1, "कस्टोडियन", -0.3), at(1, "अध्यक्ष", -0.3)]
S[2]["fill_at"] = at(2, "भारत ने", -0.2); S[2]["fill_dur"] = 3.5; S[2]["count_at"] = at(2, "बाईस", -0.3); S[2]["mix_at"] = at(2, "ज़्यादातर", -0.2)
S[3]["rule_at"] = 0.4; S[3]["walk_at"] = at(3, "हर क़ैदी", -0.2); S[3]["guard_at"] = at(3, "साथ में", -0.1); S[3]["q_at"] = at(3, "और पूछा", -0.1)
S[4]["doc_at"] = at(4, "अमेरिकी", -0.2); S[4]["stamp_at"] = at(4, "तेईस जनवरी", -0.2)
S[5]["n_at"] = at(5, "अट्ठासी क़ैदी", -0.2); S[5]["india_at"] = at(5, "और जब", -0.1); S[5]["s_at"] = [at(5, "चौहत्तर", -0.2), at(5, "बारह", -0.2), at(5, "दो दक्षिण", -0.2)]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, {k: v for k, v in s.items() if k.endswith("_at")})
