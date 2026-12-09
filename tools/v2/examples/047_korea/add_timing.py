import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["flag_at"] = at(0, "भारत को", -0.2); S[0]["trust_at"] = at(0, "लेकिन तभी", 0.0); S[0]["job_at"] = at(0, "और भारत ने", -0.1)
S[1]["inv_at"] = at(1, "तीन साल", -0.2); S[1]["un_at"] = at(1, "दक्षिण कोरिया की तरफ़", -0.1); S[1]["cn_at"] = at(1, "और उत्तर कोरिया की", -0.1); S[1]["pow_at"] = at(1, "इस लड़ाई", -0.1)
S[2]["pow_at"] = at(2, "लेकिन बाईस", -0.2); S[2]["sides_at"] = at(2, "और दोनों पक्ष", -0.2); S[2]["q_at"] = at(2, "तो सवाल", -0.1)
S[3]["route_at"] = at(3, "भारत के क़रीब", -0.3); S[3]["route_dur"] = 3.5; S[3]["c_at"] = [at(3, "कस्टोडियन", -0.3), at(3, "अध्यक्ष", -0.3)]
S[4]["fill_at"] = at(4, "भारत ने", -0.2); S[4]["fill_dur"] = 3.5; S[4]["count_at"] = at(4, "बाईस", -0.3); S[4]["mix_at"] = at(4, "ज़्यादातर", -0.2)
S[5]["rule_at"] = 0.4; S[5]["walk_at"] = at(5, "हर क़ैदी", -0.2); S[5]["guard_at"] = at(5, "साथ में", -0.1); S[5]["q_at"] = at(5, "और पूछा", -0.1)
S[6]["doc_at"] = at(6, "अमेरिकी", -0.2); S[6]["stamp_at"] = at(6, "तेईस जनवरी", -0.2)
S[7]["n_at"] = at(7, "अट्ठासी क़ैदी", -0.2); S[7]["india_at"] = at(7, "जब भारतीय", -0.1); S[7]["s_at"] = [at(7, "चौहत्तर", -0.2), at(7, "बारह", -0.2), at(7, "दो दक्षिण", -0.2)]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
