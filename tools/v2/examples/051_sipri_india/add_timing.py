import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["age_at"] = at(0, "हैरानी", -0.1); S[0]["q_at"] = at(0, "कौन सी", -0.1)
S[1]["r_at"] = [at(1, "छियानवे", -0.2), at(1, "बासठवें", -0.2), at(1, "अड़तालीसवें", -0.2)]; S[1]["note_at"] = at(1, "भारत की सबसे बड़ी", 0.3)
S[2]["r_at"] = [at(2, "लेकिन हिंदुस्तान", -0.2), at(2, "और भारत इलेक्ट्रॉनिक्स", -0.2), at(2, "ऐंडुरिल", -0.2), at(2, "पैलंटिर", -0.2)]; S[2]["note_at"] = at(2, "दोनों इनसे", -0.1)
S[3]["big_at"] = at(3, "अड़तीस", -0.3); S[3]["b_at"] = [at(3, "दो हज़ार तेरह", -0.2), at(3, "बासठ प्रतिशत", -0.8), at(3, "बासठ प्रतिशत", -0.1)]; S[3]["stamp_at"] = at(3, "बासठ प्रतिशत", -0.1)
S[3]["big_at"] = min(S[3]["big_at"], S[3]["stamp_at"])
S[4]["big_at"] = 0.3; S[4]["b_at"] = [at(4, "दो हज़ार तेरह", -0.2), at(4, "दो हज़ार तेरह", 0.5), at(4, "एक लाख", -0.2)]; S[4]["stamp_at"] = at(4, "क़रीब चार", -0.1)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
