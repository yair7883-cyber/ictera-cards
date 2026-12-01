import json, sys
d = [float(x) for x in sys.argv[2:8]]
L = {}
L[0] = 0.3; L[1] = L[0] + d[0] + 0.15
T = {"move0": L[1] + 0.2, "x14": L[1] + 1.6, "hook": L[0] + 1.55 + 0.15}
T["globe_in"] = L[1] + d[1] + 0.35; L[2] = T["globe_in"] + 0.3
T["equator"] = L[2] + d[2] * 0.6; T["il"] = L[2] + d[2] + 0.2; L[3] = T["il"] + 0.15
T["dive0"] = L[3] + d[3] + 0.25; L[4] = T["dive0"] + 0.1; T["dive1"] = max(L[4] + d[4] + 1.6, T["dive0"] + 5.5)
T["reveal"] = T["dive1"] + 0.35; L[5] = T["reveal"] + 0.25; T["end"] = L[5] + d[5] + 2.2
txt = ["הנה עובדה שלא ידעתם על העולם|גרינלנד ואפריקה|על המפה, הן נראות כמעט באותו גודל", "במציאות, אפריקה גדולה ממנה פי 14",
       "המפה הזאת נבנתה במאה ה-16, לניווט בים|היא שומרת על כיוונים|אבל מנפחת כל מה שרחוק מקו המשווה",
       "גם ישראל נראית בה גדולה בכמעט 40%", "אבל יש מקומות שצריך לראות|בגודל האמיתי", ""]
caps = []
for i, s in enumerate(txt):
    parts = s.split("|"); w = [len(p) for p in parts]; t0 = L[i]
    for p, n in zip(parts, w):
        dt = d[i] * n / max(sum(w), 1); caps.append([round(t0, 2), round(t0 + dt, 2), p]); t0 += dt
T["captions"] = caps; T["vo"] = [round(L[i], 2) for i in range(6)]
json.dump(T, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print({k: round(v, 2) for k, v in T.items() if not isinstance(v, list)})
