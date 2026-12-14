import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["age_at"] = at(0, "और इनमें से", -0.1); S[0]["q_at"] = at(0, "कौन हैं ये", -0.1)
S[1]["count_dur"] = 2.5; S[1]["bars_at"] = at(1, "साल दो हज़ार पच्चीस", -0.2); S[1]["stamp_at"] = at(1, "रिकॉर्ड", -0.1)
S[2]["c_at"] = [at(2, "ऐंडुरिल की", -0.3), at(2, "और पैलंटिर", -0.2)]
S[3]["doc_at"] = at(3, "और सिपरी के", -0.4); S[3]["stamp_at"] = at(3, "बाक़ी हथियार", -0.2)
S[4]["r_at"] = [at(4, "हिंदुस्तान", -0.2), at(4, "भारत इलेक्ट्रॉनिक्स", -0.2), at(4, "यानी", 0.2), at(4, "यानी", 0.7), at(4, "और मझगाँव", -0.2)]; S[4]["note_at"] = at(4, "अभी भी", -0.1)
S[5]["race_at"] = 0.4; S[5]["cmp_at"] = at(5, "और भारत की तीनों", -0.2)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
