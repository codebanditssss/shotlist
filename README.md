# shotlist

Paste a link to a viral video. Get a shot-by-shot breakdown and a text-to-video prompt to recreate every shot.

![demo](assets/demo.gif)

[Watch the full video with sound](assets/demo.mp4)

## Use

```bash
export GMI_API_KEY=...        # https://console.gmicloud.ai
python shotlist.py https://x.com/<user>/status/<id>
python shotlist.py ./clip.mp4
```

Needs Python 3 and ffmpeg. No other dependencies.

It downloads the video, samples frames, and a vision model on [GMI Cloud](https://gmicloud.ai) writes the shot list. For each shot you get framing, camera move, on-screen text, transition, palette, and a recreate prompt. It ends with style rules and what the hook is.

Options: `--model`, `--frames N` (default 20), `--out shotlist.md`.

See [examples-kling-launch.md](examples-kling-launch.md) for real output.

## Does it work?

Short version, details in [TESTING.md](TESTING.md):

- Ran on 3 videos: 15 to 19 shots each, 24 to 42 seconds.
- Checked against ffmpeg scene detection: every boundary it listed was a real cut. It finds 91% to 100% of cuts on the videos I checked, and merges very fast cut clusters.
- Bad URL, bad key, missing file and posts with no video fail with a clear message.
- Recreate prompts, fed to Luma Ray 3.2, reproduce subject, action and camera. They do not reproduce art style.

![recreate test](assets/recreate-test.jpg)
