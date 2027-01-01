import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["q_at"] = at(0, "लेकिन कहाँ", -0.1)
S[1]["e_at"] = [0.3, at(1, "इसकी क़ीमत", -0.2), at(1, "और अब", -0.1)]
S[2]["c_at"] = [at(2, "रॉयटर्स", -0.2), at(2, "वहीं एक", -0.2)]; S[2]["stamp_at"] = at(2, "इस दावे", 0.0)
S[3]["doc_at"] = at(3, "भारत के वायुसेना", -0.2); S[3]["stamp_at"] = at(3, "गेम-चेंजर", 0.2)
a = at(4, "पाँच लड़ाकू", -0.2); S[4]["j_at"] = [a + 0.25 * i for i in range(5)]; S[4]["b_at"] = at(4, "बड़ा विमान", -0.3); S[4]["c_at"] = at(4, "पाकिस्तान ने इस", -0.2)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
