#!/usr/bin/env python3
"""Build an episode video in one command.

  python3 build.py episodes/mj-vs-lebron
      -> PREVIEW without voice (timings estimated from the script)

  python3 build.py episodes/mj-vs-lebron --voice voiceover.mp3
      -> FINAL video: scenes, cards and captions re-synced on the real voice (pauses between paragraphs)

  python3 build.py episodes/mj-vs-lebron --voice voiceover.mp3 --words words.json
      -> FINAL video with word-accurate captions (word timestamps from a transcription, e.g. ElevenLabs Scribe)

Options: --skip-render (reuse the last rendered frames), --cover 4.8 (time of the cover still)
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(cmd):
    print('$', ' '.join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('episode', type=Path)
    ap.add_argument('--voice', type=Path, help='voice-over audio file (mp3/wav/m4a)')
    ap.add_argument('--words', type=Path, help='word timestamps JSON of that voice-over')
    ap.add_argument('--skip-render', action='store_true')
    ap.add_argument('--cover', type=float, default=4.8)
    a = ap.parse_args()
    ep = a.episode.resolve()
    name = ep.name

    timing = [sys.executable, 'engine/timing.py', ep]
    if a.voice and a.words:
        timing += ['--words', a.words.resolve(), '--voice', a.voice.resolve()]
    elif a.voice:
        timing += ['--audio', a.voice.resolve()]
    elif a.words:
        sys.exit('--words needs --voice too')
    run(timing)

    if not a.skip_render:
        run(['node', 'engine/render.js', ep])
        run(['node', 'engine/render.js', ep, '--stills', str(a.cover), '--clean'])
    run([sys.executable, 'engine/audio.py', ep])

    out_dir = ROOT / 'output'
    final = out_dir / (f'{name}_FINAL.mp4' if a.voice else f'{name}_PREVIEW_sans_voix.mp4')
    run(['ffmpeg', '-y', '-v', 'error', '-i', out_dir / f'{name}_video.mp4', '-i', out_dir / f'{name}_audio.wav',
         '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
         '-movflags', '+faststart', final])
    cover = out_dir / 'stills' / f'{name}_{a.cover:.2f}s.png'
    if cover.exists():
        run(['ffmpeg', '-y', '-v', 'error', '-i', cover, '-q:v', '2', out_dir / f'{name}_cover.jpg'])
    print(f'\nDone: {final}')


if __name__ == '__main__':
    main()
