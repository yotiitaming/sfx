#!/usr/bin/env python3
"""Coupe le silence au début des sons et convertit les WAV en MP3.

Usage : python3 tools/trim_lead.py <dossier_source> <dossier_sortie>
Garde l'arborescence. Affiche "fichier,ms_coupees" pour chaque son.

- Seuil : 30 dB sous le pic du son (borné entre -60 et -45 dBFS).
- Garde 5 ms avant l'attaque, fondu d'entrée de 3 ms.
- Un MP3 avec moins de 10 ms de blanc est copié tel quel (pas de ré-encodage).
- Les boucles (nom contenant "Loop") ne sont jamais coupées.
- Encodage : MP3 128 kbps.
"""
import os
import shutil
import subprocess
import sys

import numpy as np

SR = 44100
AUDIO = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aif", ".aiff")


def lead_samples(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, np.float32))
    if not len(a) or a.max() == 0:
        return 0
    pk = 20 * np.log10(a.max())
    thr = max(-60, min(-45, pk - 30))
    i = int(np.argmax(a > 10 ** (thr / 20)))
    return max(0, i - int(0.005 * SR))


def main(src, dst):
    for root, _, files in os.walk(src):
        for fn in sorted(files):
            base, ext = os.path.splitext(fn)
            if ext.lower() not in AUDIO:
                continue
            f = os.path.join(root, fn)
            out = os.path.join(dst, os.path.relpath(root, src), base + ".mp3")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            start = 0 if "Loop" in fn else lead_samples(f)
            if start < 0.010 * SR:
                start = 0
            if start == 0 and ext.lower() == ".mp3":
                shutil.copyfile(f, out)
            else:
                af = (f"atrim=start_sample={start},asetpts=PTS-STARTPTS,afade=t=in:d=0.003"
                      if start else "anull")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", af,
                                "-c:a", "libmp3lame", "-b:a", "128k", out], check=True)
            print(f"{base}.mp3,{start * 1000 / SR:.0f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
