# YYS29 — 3 video motion iklan Meta (Sistem Tata Kelola Yayasan)

Hasil jadi ada di `out/`:

| Kode | 9:16 (1080×1920) | 4:5 (1080×1350) |
|---|---|---|
| R1 Tebak tugas siapa | `YYS29-R1-9x16.mp4` | `YYS29-R1-4x5.mp4` |
| R3 Saat jabatan diserahkan | `YYS29-R3-9x16.mp4` | `YYS29-R3-4x5.mp4` |
| N4 Rapat sudah sepakat | `YYS29-N4-9x16.mp4` | `YYS29-N4-4x5.mp4` |

Semua 23,5 detik, 30 fps, H.264 + AAC. Zona aman 9:16: 250 px atas dan 340 px bawah kosong.

## Sumber
- `YYS29-*.html` — satu berkas per video. Buka langsung di browser untuk menonton (autoplay + loop).
  `?r=45` untuk versi 4:5, `?t=12.5` untuk membekukan di detik tertentu.
- `engine.js` — mesin animasi deterministik (semua gerak fungsi dari waktu).
- `audio.py` — musik dan efek suara disintesis dengan numpy.
- `render.mjs` + `render-all.sh` — render frame-by-frame ke MP4 (Playwright + ffmpeg).

Render ulang semua: `./render-all.sh` (butuh Node, Playwright, Python + numpy, ffmpeg).
