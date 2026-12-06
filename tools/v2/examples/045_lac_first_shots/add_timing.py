import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["crack_at"] = at(0, "सात सितंबर", -0.2); S[0]["q_at"] = at(0, "पर सवाल", -0.1)
S[1]["rule_at"] = at(1, "उन्नीस सौ", -0.2); S[1]["c_at"] = [at(1, "जहाँ असम", -0.2)]; S[1]["p_at"] = [at(1, "उन्नीस सौ", 1.0), at(1, "बीस अक्टूबर", -0.2)]
S[2]["c_at"] = [at(2, "गलवान", -0.2), at(2, "हथियार", -0.3), at(2, "फिर भी", -0.1)]; S[2]["why_at"] = at(2, "फिर भी", 0.8)
S[3]["s_at"] = [at(3, "भारतीय सेना", -0.2), at(3, "पर चीन", -0.2)]
S[4]["l_at"] = [at(4, "उन्नीस सौ", -0.2), at(4, "यानी", -0.2), at(4, "चलाई किसने", -0.1)]
S[5]["fill_at"] = at(5, "सौ से", -0.6); S[5]["fill_dur"] = 2.5; S[5]["stamp_at"] = at(5, "इसकी", -0.1)
S[6]["e_at"] = [at(6, "मॉस्को", -0.4), at(6, "फ़रवरी", -0.2), at(6, "अक्टूबर", -0.2)]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, {k: v for k, v in s.items() if k.endswith("_at")})
