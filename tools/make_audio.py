"""Generate British-voice narration mp3s with edge-tts. Skips files that already exist.
Usage:  python tools/make_audio.py [voice]     (default en-GB-RyanNeural)"""
import asyncio, json, pathlib, sys
import edge_tts

VOICE = sys.argv[1] if len(sys.argv) > 1 else "en-GB-RyanNeural"
d = pathlib.Path(__file__).resolve().parent.parent / "assets" / "audio"
manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))

async def one(sem, h, text):
    f = d / f"{h}.mp3"
    if f.exists() and f.stat().st_size > 0:
        return
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, VOICE).save(str(f))
                print("ok", h); return
            except Exception as e:
                print("retry", h, e); await asyncio.sleep(2 * (attempt + 1))
        print("FAILED", h)

async def main():
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(one(sem, h, t) for h, t in manifest.items()))

asyncio.run(main())
print("done:", len(list(d.glob("*.mp3"))), "of", len(manifest))
