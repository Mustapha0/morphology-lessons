"""Collect every narrated sentence from all chapters -> assets/audio/manifest.json
Needs: pip install playwright && playwright install chromium  (run on a PC/laptop, not Termux)."""
import json, pathlib
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for f in sorted(root.glob("ch*/index.html")):
        if f.parent.name == "chapter-template": continue
        pg.goto(f.as_uri())
        items = pg.evaluate("""()=>{const o=[];const S=window.__SECTIONS||[];
          for(const s of S)for(const st of s.steps){const t=st.say||Lesson.strip(st.cap||'');if(t)o.push(t);}
          const h=window.__h53;return o;}""")
        for t in items:
            h = pg.evaluate("t=>window.__hash(t)", t)
            out[h] = t
    b.close()
d = root / "assets" / "audio"; d.mkdir(parents=True, exist_ok=True)
(d / "manifest.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
print(len(out), "sentences")
