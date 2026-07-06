# Example — Six Hours at the Desk

The study-desk video from the skill's roadmap, featuring the previously-undesigned **sleeping Burt** (closed eyes, drooped antennae, folded wings, rising Zzz — added to the rig in `burton-motion-videos/scripts/burt_poses_ext.py`). Claim: "I studied for six hours… so I'm definitely improving." The alarm clock is the interrupt; the sleeper springs awake, then is back asleep in the lesson mini (the loop joke). Takeaway: *time is not focus.*

| File | What it is |
|------|-----------|
| `six-hours-at-the-desk.mp4` | Final render (1080×1920, 30fps) |
| `*_video.py` / `long_video.py` | Production render script — every beat as a function of `t` |
| `*_scene.py` | Scene generator (boards + animation share the same functions) |
| `*-beat-boards.png` | The 5 approval stills as a contact sheet |
| `keyframe-strip*.png` | Sampled moments inspected before the full render |
| `vo-script.md` | The dry-tutor VO lines (record with Sammy, then re-mix per render-pipeline.md) |

Built with the [`burton-motion-videos`](../../burton-motion-videos) skill — see its SKILL.md for the
pipeline (boards → motion → render → sound) and the QA gates each stage passed.

## Reproduce

```bash
pip install cairosvg numpy   # macOS: brew install cairo ffmpeg; export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib
python3 <video script>.py 0 210 1080 && python3 <video script>.py 210 420 1080
python3 ../make_audio.py <court|desk|museum2|long>
ffmpeg -y -framerate 30 -i vframes/f%04d.png -i audio.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest out.mp4
```
