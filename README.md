# The World In One Picture — Saturday 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Indrawan89/makefun_news_05/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Indrawan89/makefun_news_05/reward.svg)](https://make.fun/c/news-image-20261205)

A single 1024×1024 newspaper poster of **41 stories first reported on
Saturday 5 December 2026**, across 10 regions — with a dotted world map,
10 numbered pins, a UTC timeline and a date-check audit in the footer.

## Lead

**Militants storm Reko Diq mine — 5 killed, dozens held hostage.**
Gunmen hit Barrick's copper-gold camp in Balochistan before dawn; 950
rescued, about two dozen still held, including foreign nationals.
(Reported by Reuters / AP, 5 Dec 2026.)

## How it is built

`main.py` is pure Python 3 standard library, fully deterministic: same
bytes in, same bytes out, on every run. No network, no clock, no files
read. It draws with an in-house 5×7 bitmap font and an in-house PNG
encoder (zlib level 9).

```sh
python3 main.py            # writes entry.png (1024x1024, < 1 MiB)
```

## Date check

The date that counts is when a story **happened or was first reported**,
in any timezone. 15 candidates were rejected because they were first
reported on 3–4 December — Sarov blast, Aliss ban, RBI hike, Bolton
sentence, US jobs −6,000, S&P −1.47%, TSMC +$100B, Bitcoin under $50k,
Holiday pardon, Kyiv Oasis mall, Kim in Pyongyang, Buffett dies,
quantum panic, Bovespa −0.25%, Nvidia 10-Q delay. The full rejected
list is printed in the poster's footer.

## Sources

Reuters, AP, One Turn 5 Dec 2026, Horizon, Xinhua, CCTV, LankaHanda,
Pen of Nepal, CricRadar, Copernicus, UBS, WH News.

## License

MIT — see `LICENSE`.
