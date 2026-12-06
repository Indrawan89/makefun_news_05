# PROGRESS — news-image-20261205

## Build log (5 Des 2026, WIB)

- 20:50 WIB — user: "Gas malam ini" (build only; no push, no submit).
- Kit resmi diunduh + diekstrak: `~/workspace/makefun/kit-news-image-20261205/`
  (kit inner: `news-image-20261205-kit/`, RULES.txt dibaca penuh).
- Riset: `~/workspace/makefun/news-image-20261205-research.md` dibaca penuh
  (38 cerita + 12 brief, One Turn 5 Des + Reuters/AP 5 Des).
- Date-check tiap cerita ke AP/Reuters/sumber primer; yang dihitung
  tanggal KEJADIAN atau PERTAMA DILAPORKAN.
- `main.py` ditulis FRESH dari nol (pure stdlib, font bitmap 5x7 sendiri,
  Canvas sendiri, encoder PNG sendiri). Bug font huruf kecil ditemukan
  saat verifikasi visual pass 1 (huruf kecil dirender spasi) — diperbaiki
  dengan uppercase di `Canvas.text`.
- Pin Eropa (Paris/Kyiv/Geneva) bertumpuk di pass 1 — diperbaiki dengan
  offset + leader line.
- Render: `entry.png` 1024x1024, 43.167 byte, sha256
  `48fce76327f41eeec0e053378604de73b6197a26dd4272a00fd7c5a8ec6b90bf`.
- Verifikasi visual: 2 pass (full poster + crop 2x lead, sel 01, peta).
  Judul lead besar, semua judul + ringkasan terbaca, peta + 10 pin
  terpisah, timeline UTC jelas, footer audit + sumber jelas.
- Determinisme: 2x run byte-identik; clean-room (copy main.py ke /tmp)
  byte-identik.

## 41 cerita final (lead + 10 region x 4)

- LEAD (South Asia): Militants storm Reko Diq mine — 5 killed, dozens
  held hostage (Reuters/AP, 5 Des).
- 01 Middle East: Iran blames friendly fire (F-16); tankers ablaze off
  UAE; Saudi stops Houthi missile; Hezbollah protests turn tense.
- 02 Ukraine + E. Europe: Russian strikes kill 4 in Kyiv/Kaniv; MI6
  600,000+ Russians killed; Russia summons UK/French envoys; Russia
  builds up near Finland.
- 03 Western Europe: France/UK condemn Kremlin lies; Denmark opens door
  to US troops (Greenland); Lagarde chosen to lead WEF; laser scan hints
  at lost Colosseum text.
- 04 Africa: Gambia votes for president; Ethiopia backs presidential
  rule; 100+ die as migrant boat sinks (Mauritania); 23 migrants die
  off Tunisia.
- 05 South Asia: Sri Lanka win carrom worlds; Nepal hold two polls at
  once; UAE beat Jersey by 8 wickets; Kuwait beat Canada by 3 wickets.
- 06 East Asia: Fujian tunnel fire kills 26; Japan spots Russian
  helicopter (Senkaku); China tested satellite weapon; Pallister wins
  3 golds in Beijing.
- 07 SE Asia + Oceania: Papua unrest toll reaches 62; Malang pupil death
  exposes bullying; cyborg insects for quake rescue; teen smashes
  58-year sprint mark.
- 08 North America: Hasan faces firing squad today (1pm CT); blue
  suckers live past 130 years; NASA astronaut to run space marathon;
  China hackers used AI on US agencies.
- 09 Latin America: OECD cuts Argentina growth to 0.8%; leaflets rain
  over Havana; drone video shows Mexico cartel war; gunmen seize
  Cartagena supermarket.
- 10 Global: El Nino strongest on record; November first month past 2C;
  hidden glaciers found on Mars; billionaires hit record wealth.

## Ditolak date-check (15, di footer poster)

Sarov blast (3 Des), Aliss ban (4 Des), RBI hike (4 Des), Bolton
sentence (4 Des), US jobs -6,000 (4 Des), S+P -1.47% (4 Des),
TSMC +$100B (4 Des), Bitcoin under $50k (4 Des), Holiday pardon
(4 Des), Kyiv Oasis mall (3 Des), Kim in Pyongyang (4 Des), Buffett
dies (2 Des), quantum panic (3 Des), Bovespa -0.25% (4 Des),
Nvidia 10-Q delay (4 Des).

## Catatan jujur

- F-16 dipakai hanya dengan framing 5 Des (klaim Iran + retraksi Mehr),
  bukan sebagai kecelakaan 4 Des.
- Eksekusi Hasan ditulis sebagai terjadwal hari ini 1pm CT, bukan sudah
  terjadi (saat poster dibuat belum terjadi).
- Beberapa cerita kecil (carrom, blue suckers, glacier Mars) diambil
  dari digest 5 Des (One Turn/Horizon) dengan tanggal digest sebagai
  sumber — bukan verifikasi AP/Reuters satu per satu.
- Poster dibuat ~21:30 WIB 5 Des; berita malam 5 Des (setelah itu)
  tidak masuk — sama seperti edisi 4 Des.
