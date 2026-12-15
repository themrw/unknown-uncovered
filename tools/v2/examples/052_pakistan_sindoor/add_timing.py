import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["price_at"] = at(0, "और इसकी", -0.1)
S[1]["i_at"] = [at(1, "एयर डिफ़ेंस", -0.2), at(1, "निगरानी", -0.2), at(1, "सैन्य संचार", -0.2)]
S[2]["e_at"] = [at(2, "अगस्त", -0.2), at(2, "दिसंबर", -0.2), at(2, "और रिपोर्ट", -0.1)]
S[3]["b_at"] = [0.4, at(3, "दो दशमलव", -0.2), at(3, "तीन ट्रिलियन", -0.2)]; S[3]["big_at"] = at(3, "बीस प्रतिशत", -0.2); S[3]["stamp_at"] = at(3, "तीन ट्रिलियन", 0.6)
S[4]["b_at"] = [0.4, at(4, "आठ ट्रिलियन", -0.2)]; S[4]["big_at"] = at(4, "तीन गुना", -0.2); S[4]["stamp_at"] = at(4, "और पाकिस्तान पर", -0.1)
S[5]["doc_at"] = 0.5; S[5]["stamp_at"] = at(5, "पाकिस्तान की उत्पादन", -0.1)
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
