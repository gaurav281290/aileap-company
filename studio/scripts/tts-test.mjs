import { KokoroTTS } from "kokoro-js";
const t0 = Date.now();
const tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "q8", device: "cpu" });
console.log("loaded", Date.now() - t0, "ms");
const voices = ["am_michael", "am_adam", "af_heart", "bm_george"];
for (const v of voices) {
  const t = Date.now();
  const audio = await tts.generate("Your phone can now book a table, answer emails, and plan your trip while you sleep. Here is how.", { voice: v, speed: 1.05 });
  await audio.save(`/private/tmp/claude-501/s/695329096055/scratchpad/voice-${v}.wav`);
  console.log(v, Date.now() - t, "ms");
}
