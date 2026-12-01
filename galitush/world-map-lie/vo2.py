import sys, glob, torch, torchaudio as ta
from dicta_onnx import Dicta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
out, dmodel = sys.argv[1], glob.glob(sys.argv[2] + "/*.onnx")[0]
lines = ["גרינלנד ואפריקה. על המפה, הן נראות כמעט באותו גודל.",
         "במציאות, אפריקה גדולה ממנה פי ארבעה עשר.",
         "המפה הזאת נבנתה במאה השש עשרה, לניווט בים. היא שומרת על כיוונים, אבל מנפחת כל מה שרחוק מקו המשווה.",
         "גם ישראל נראית בה גדולה בכמעט ארבעים אחוז.",
         "אבל יש מקומות שצריך לראות בגודל האמיתי.",
         "מקרוב."]
d = Dicta(dmodel); m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
for i, t in list(enumerate(lines))[int(sys.argv[3]):]:
    t = d.add_diacritics(t)
    for k in range(3):
        torch.manual_seed(100 * i + k)
        ta.save(f"{out}/l{i}_{k}.wav", m.generate(t, language_id="he", exaggeration=0.45, cfg_weight=0.5, temperature=0.7), m.sr)
        print("done", i, k, flush=True)
