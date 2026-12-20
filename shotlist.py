#!/usr/bin/env python3
"""shotlist: turn any video (file, direct URL, or X post URL) into a shot-by-shot breakdown
with a text-to-video prompt per shot, using a vision model on GMI Cloud.

usage: shotlist.py <video|url> [--model MODEL] [--frames N] [--out shotlist.md]
needs: ffmpeg, GMI_API_KEY in the environment
"""
import argparse, base64, json, os, re, subprocess, sys, tempfile, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("--model", default="google/gemini-3.8-flash")
ap.add_argument("--frames", type=int, default=20); ap.add_argument("--out", default="shotlist.md")
a = ap.parse_args()
KEY = os.environ.get("GMI_API_KEY") or sys.exit("set GMI_API_KEY")
tmp = tempfile.mkdtemp()

def resolve(src):
    m = re.search(r"(?:x|twitter)\.com/([^/]+)/status/(\d+)", src)
    if m:
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.fxtwitter.com/{m.group(1)}/status/{m.group(2)}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["tweet"]
        except Exception:
            sys.exit("could not fetch that post (deleted, private, or the URL is wrong)")
        vids = (d.get("media") or {}).get("videos") or sys.exit("no video in that post")
        src = vids[0]["url"]
    if not src.startswith("http") and not os.path.exists(src):
        sys.exit(f"not a file or URL: {src}")
    if src.startswith("http"):
        p = os.path.join(tmp, "in.mp4"); open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()); return p
    return src

video = resolve(a.src)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).decode())
n = min(a.frames, max(6, int(dur * 3)))
fps = n / dur
subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", f"fps={fps:.4f},scale=640:-1", "-q:v", "4", os.path.join(tmp, "f%03d.jpg")])
frames = sorted(f for f in os.listdir(tmp) if f.startswith("f"))
content = [{"type": "text", "text": f"""You are a film editor reverse-engineering a {dur:.1f}s video. Below are {len(frames)} frames sampled evenly; frame i is at t = (i-1)*{1/fps:.2f}s.
Return a shot list in Markdown. For each shot: `## Shot N · start–end s`, then bullets: **Framing**, **Camera/motion**, **On-screen text**, **Transition in**, **Palette**, and **Recreate prompt** (one self-contained text-to-video prompt, 1-2 sentences, no brand names).
Finish with `## Style rules` (5 bullets: pacing, palette, type, motion, sound cues you infer) and `## Hook` (what happens in the first 1.5 s)."""}]
for i, f in enumerate(frames):
    b = base64.b64encode(open(os.path.join(tmp, f), "rb").read()).decode()
    content.append({"type": "text", "text": f"t={i/fps:.1f}s"}); content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b}})
def ask(max_tokens):
    req = urllib.request.Request("https://api.gmi-serving.com/v1/chat/completions", data=json.dumps({"model": a.model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": content}]}).encode(), headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "User-Agent": "shotlist/1.0"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        sys.exit("GMI API error %s: %s" % (e.code, "check GMI_API_KEY" if e.code in (401, 403) else e.read().decode()[:200]))
    c = r["choices"][0]
    return c["message"]["content"] or "", c.get("finish_reason")

out, why = ask(16000)
if why == "length" or "## Hook" not in out:
    out, why = ask(32000)
if "## Hook" not in out:
    print("warning: the model's answer looks incomplete", file=sys.stderr)
open(a.out, "w").write(out); print(out)
