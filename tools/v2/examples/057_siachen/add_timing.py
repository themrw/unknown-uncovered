import json
spec = json.load(open("spec.json")); durs = json.load(open("vo/durs.json")); S = spec["scenes"]; lead = spec.get("lead", 0.0)
def at(i, sub, off=0.0):
    vo = S[i]["vo"]; k = vo.find(sub); assert k >= 0, (i, sub)
    return round(max(0.0, lead + k / len(vo) * durs[i] + off), 2)
S[0]["q_at"] = at(0, "और फिर", -0.1)
S[1]["s_at"] = 0.5; S[1]["c_at"] = [at(1, "अस्सी के", -0.1)]
S[2]["p_at"] = 0.3; S[2]["l_at"] = [0.9, at(2, "बहुत बड़ा", -0.2), at(2, "लंदन", 0.0)]; S[2]["stamp1_at"] = at(2, "लेकिन वही", 0.3); S[2]["stamp2_at"] = at(2, "और ये ख़बर", 0.0)
S[3]["p_at"] = at(3, "सत्रह", -0.3); S[3]["i_at"] = at(3, "इसलिए", 0.0); S[3]["x_at"] = at(3, "चार दिन", 0.0); S[3]["g_at"] = at(3, "चार दिन", -0.1); S[3]["b_at"] = at(3, "बैसाखी", -0.1)
S[4]["a_at"] = at(4, "एक-एक", -0.2); S[4]["a_dur"] = 3.5; S[4]["m_at"] = at(4, "इस मिशन", 0.0)
S[5]["f_at"] = 0.3; S[5]["e_at"] = at(5, "लेकिन भारतीय", -0.1); S[5]["ch_at"] = [at(5, "सियाचिन में", 0.0), at(5, "एक सौ दस", -0.1), at(5, "कड़ाके", -0.1)]
json.dump(spec, open("spec.json", "w"), ensure_ascii=False, indent=1)
for i, s in enumerate(S): print(i, s["type"], {k: v for k, v in s.items() if k.endswith("_at")})
