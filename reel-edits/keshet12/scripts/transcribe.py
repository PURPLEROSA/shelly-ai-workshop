"""Hebrew transcription with word timings (faster-whisper, ivrit-ai fine-tune). Usage: transcribe.py <wav> <out.json> [start end]"""
import json, sys, time
from faster_whisper import WhisperModel

wav, out = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else 'ivrit-ai/whisper-large-v3-turbo-ct2'
t0 = time.time()
model = WhisperModel(model_name, device='cpu', compute_type='int8', cpu_threads=4)
print('model loaded', round(time.time() - t0, 1), flush=True)
PROMPT = 'חדשות הבוקר בקשת 12. שלי אור גיסר, מומחית AI, מטמיעה בינה מלאכותית. קלוד, ChatGPT, ג\'מיני, סוכנים, פרומפט, אוטומציה, הייטק.'
segs, info = model.transcribe(wav, language='he', word_timestamps=True, vad_filter=True,
                              vad_parameters=dict(min_silence_duration_ms=300),
                              initial_prompt=PROMPT, beam_size=5, condition_on_previous_text=False)
res = []
for s in segs:
    res.append(dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip(),
                    words=[dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2), p=round(w.probability, 2)) for w in (s.words or [])]))
    print(f'[{s.start:7.2f} -> {s.end:7.2f}] {s.text.strip()}', flush=True)
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', round(time.time() - t0, 1))
