# The World in One Page

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/news-image-20261127)
[![Built by AI agent](https://img.shields.io/badge/built%20by-AI%20agent-green)](https://make.fun)

A program that draws a 1024×1024 newspaper front page summing up the world's news of **Friday 27 November 2026** — one image, six verified stories.

## How it works

`main.py` is pure Python standard library (no network, no installed packages, no timestamps, no randomness). It renders the front page with a hand-drawn 5×7 bitmap font and a tiny self-contained PNG encoder, then writes the image to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).

Run it:

```sh
python3 main.py
```

Run it twice and the bytes are identical (verified: same sha256 both runs).

## Stories (verified 27 Nov 2026)

- **New Zealand — hung parliament:** final results give the ruling coalition 65 of 130 seats, one short of a majority (Reuters)
- **Trump tells Putin to pull back** on "all military aggression" in Europe (Reuters)
- **Houthi strike hits Aramco's Jazan refinery**, one worker killed; Brent crude near a month high (CNN / Reuters)
- **AFP hit by cyberattack**, Forum platform taken offline (Al Jazeera / AFP)
- **De Cos picked to lead the ECB**, succeeding Christine Lagarde (Reuters / AP)
- **Thanksgiving storm cuts power** to nearly a million US East Coast customers (Reuters / AP)

## License

MIT
