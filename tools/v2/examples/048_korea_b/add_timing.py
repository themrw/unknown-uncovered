import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["pow_at"] = at(0, "लेकिन बाईस", -0.2); S[0]["sides_at"] = at(0, "और दोनों पक्ष", -0.2); S[0]["q_at"] = at(0, "तो सवाल", -0.1)
S[1]["inv_at"] = at(1, "तीन साल", -0.2); S[1]["un_at"] = at(1, "दक्षिण कोरिया की तरफ़", -0.1); S[1]["cn_at"] = at(1, "और उत्तर कोरिया की", -0.1); S[1]["pow_at"] = at(1, "इस लड़ाई", -0.1)
S[2]["route_at"] = at(2, "भारत के क़रीब", -0.3); S[2]["route_dur"] = 3.0; S[2]["c_at"] = [at(2, "भारत के क़रीब", 0.8), at(2, "अध्यक्ष", -0.3)]
S[3]["fill_at"] = 0.6; S[3]["fill_dur"] = 3.0; S[3]["count_at"] = at(3, "बाईस", -0.3); S[3]["mix_at"] = at(3, "इनमें", -0.2)
S[4]["rule_at"] = 0.4; S[4]["walk_at"] = at(4, "हर क़ैदी", -0.2); S[4]["guard_at"] = at(4, "अकेले", 0.0); S[4]["q_at"] = at(4, "कि वो कहाँ", -0.3)
S[5]["doc_at"] = at(5, "अमेरिकी", -0.2); S[5]["stamp_at"] = at(5, "तेईस जनवरी", -0.2)
S[6]["n_at"] = 0.3; S[6]["india_at"] = at(6, "वो भारतीय", -0.1); S[6]["s_at"] = [at(6, "चौहत्तर", -0.2), at(6, "बारह", -0.2), at(6, "दो दक्षिण", -0.2)]
S[7]["flag_at"] = 0.6; S[7]["trust_at"] = at(7, "दुनिया की", -0.2); S[7]["job_at"] = at(7, "क्या ये बात", -0.1)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
