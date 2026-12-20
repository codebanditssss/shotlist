# shotlist: test report (Dec 20)

## Runs
| Input | Result |
|---|---|
| Kling 4.5 launch (52s, X post URL) | 19 shots, 40s |
| Cloud Agents (8.7s, X post URL) | 16 shots, 42s |
| Same clip as local file | 15 shots, 24s |
| Post with no video | clean error: "no video in that post" |
| Bogus post URL | clean error: "could not fetch that post" |
| Missing file | clean error: "not a file or URL" |
| Wrong API key | clean error: "GMI API error 401: check GMI_API_KEY" |

## Bug found and fixed
First version returned truncated output in 2 of 3 runs (the model's reasoning tokens ate max_tokens, so the shot list cut off mid-sentence). Fix: 16k token budget, retry at 32k if the answer is cut off or has no "## Hook" section, warn if still incomplete.

## Accuracy vs ffmpeg scene detection (select=gt(scene,0.30))
- Kling launch: 43 real cuts, 18 boundaries listed. Every listed boundary sat within 1.5s of a real cut (100% precision). It merges fast cut clusters (under-segments).
- Cloud Agents: 28 real cuts, 15 listed. Every listed boundary sat within 0.6s of a real cut.
- Caveat: frames are sampled ~2s apart on long videos, so boundaries are only as precise as that.

## Do the recreate prompts work? (Luma Ray 3.2, text-to-video, 5s 720p)
See recreate-test.jpg (left: original frame, right: frame from the generated clip).
- Glass-punch shot: yes, subject, action and camera match; character design differs.
- Sword shot: yes, white-haired swordsman, blue electric blade; art style is realistic anime, original is more stylized.
- Volleyball spike: yes, airborne spike under arena lights; the original is a flat 2D style, result is realistic.
Takeaway: prompts reproduce the content, framing and motion. They do NOT reproduce art style. Next fix: add a "Style" line per shot.

## Not tested
Windows, videos over ~60s, non-X video URLs other than direct .mp4 links.
