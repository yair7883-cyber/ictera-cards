import sys, glob, torch, torchaudio as ta
from dicta_onnx import Dicta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
out, dmodel = sys.argv[1], glob.glob(sys.argv[2] + "/*.onnx")[0]
lines = {"e": "בְּאֵר שֶׁבַע. בִּגְדֵי מְעַצְּבִים לְנָשִׁים. גָּלִיתוּשׁ."}
d = Dicta(dmodel); m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
for key, t in lines.items():
    print(t, flush=True)
    for k in range(4):
        torch.manual_seed(7 + k)
        ta.save(f"{out}/{key}_{k}.wav", m.generate(t, language_id="he", exaggeration=0.5, cfg_weight=0.5, temperature=0.7), m.sr)
