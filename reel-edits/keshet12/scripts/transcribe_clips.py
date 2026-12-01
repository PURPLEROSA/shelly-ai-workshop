"""Re-transcribe short windows for tighter word timings. Writes work/tr/clips.json with absolute source times."""
import json, subprocess, sys
from faster_whisper import WhisperModel
CLIPS = {'intro': (20.95, 26.40), 'three': (37.60, 52.25), 'story': (261.95, 284.30), 'golden': (284.30, 294.00), 'summary': (293.80, 303.5), 'whole4': (196.8, 207.2)}
PROMPT = 'חדשות הבוקר בקשת 12. איתנו שלי אור גיסר, מטמיעה בינה מלאכותית ומומחית AI. מעצבת גרפית, סטודיו קריאייטיב, מטמיעה.'
model = WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2', device='cpu', compute_type='int8', cpu_threads=4)
out = {}
for k, (a, b) in CLIPS.items():
    wav = f'work/tr/clip_{k}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', 'work/tr/audio16k.wav', wav], check=True)
    segs, _ = model.transcribe(wav, language='he', word_timestamps=True, vad_filter=False, initial_prompt=PROMPT, beam_size=5, condition_on_previous_text=False)
    ws = [dict(w=w.word.strip(), s=round(a + w.start, 2), e=round(a + w.end, 2)) for s in segs for w in (s.words or [])]
    out[k] = ws
    print(k, ' | '.join(f"{w['s']:.2f} {w['w']}" for w in ws), '\n', flush=True)
json.dump(out, open('work/tr/clips.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
