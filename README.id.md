# kvmap

[![check](https://github.com/karsawave/kvmap/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvmap/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvmap)](https://github.com/karsawave/kvmap/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · **Bahasa Indonesia**

kvmap (Karsa Wave Map) menunjukkan apa saja yang bisa terkena sebuah perbaikan. Beri nama fungsi, file, atau ID temuan dari laporan audit ([kwav](https://github.com/karsawave/kwav) atau alat lain), lalu kvmap menampilkan kode yang memakainya dan test yang menjangkaunya.

kvmap hanya membaca dan bekerja lokal. [Graphify](https://github.com/Graphify-Labs/graphify) mengurai kode di komputer Anda, tanpa LLM, dan petanya disimpan di `~/.cache/kvmap/`, di luar proyek.

## Contoh hasil

```
Peta: 29 file, 535 simbol, 951 ketergantungan

wajib_lolos: skills/kvidi/scripts/gate.py:823
Dipakai oleh 18 simbol di 5 file, dalam 2 langkah
- skills/kvidi/scripts/package.py:84 teks()
- skills/kvidi/scripts/render.py:317 susun()
- 16 lainnya
Test yang menjangkaunya: ditemukan di teks: test_render.py, test_tts.py
Langkah berikutnya: jalankan test itu setelah perubahan.
```

## Pasang

1. Pasang mesinnya: `uv tool install graphifyy` (atau `pipx install graphifyy`).
2. Di Claude Code, pasang skill beserta subagent `kvmap-navigator`:

```
/plugin marketplace add karsawave/kvmap
/plugin install kvmap@kvmap
```

Dari hasil clone, salin `skills/kvmap` ke `~/.claude/skills/` dan `agents/kvmap-navigator.md` ke `~/.claude/agents/`. Butuh Python 3.9 atau lebih baru.

## Pakai

```
/kvmap                 kode yang paling banyak dipakai
/kvmap SEC-13          apa saja yang bisa terkena perbaikan sebuah temuan
/kvmap src/api         pemakai sebuah folder, file, atau simbol
```

Pertanyaan biasa juga bisa: "apa yang rusak kalau total() diubah?" kwav tidak wajib. Kalau terpasang, `/kwav peta` hasilnya sama, dan agent atau skill lain bisa menjalankan subagent `kvmap-navigator`. Skripnya bisa dijalankan sendiri:

```
python -I skills/kvmap/scripts/map.py <proyek> [--impact TARGET ...] [--depth N] [--ignore FOLDER ...]
```

## Batasan

- Hanya kode. Dokumen dan gambar tidak dipetakan.
- Panggilan lewat route, template, dependency injection, atau string bisa terlewat, jadi nol pemakai bukan berarti tidak terpakai.
- Graphify melewatkan sebagian include dan panggilan level atas di PHP. File yang hanya menyebut nama target ditampilkan terpisah untuk dicek manual.
- Hubungan bertanda "(inferred)" adalah dugaan Graphify, bukan rujukan eksplisit di kode.

## Skill terkait

kvmap bisa dipakai sendiri. Skill lain dari keluarga yang sama ini opsional, masing-masing di repo sendiri:

| Skill | Kegunaan |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Mengaudit seluruh proyek atau satu bidang, lalu menyimpan laporan |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict atas perubahan sebelum merge atau deploy |
| [kvemo](https://github.com/karsawave/kvemo) | Riwayat temuan audit: terbuka, diperbaiki, muncul lagi |
| [GuShot](https://github.com/karsawave/gushot) | Screenshot untuk buku panduan |
| [kvidi](https://github.com/karsawave/kvidi) | Video, demo aplikasi, dan tutorial |
| [kvarti](https://github.com/karsawave/kvarti) | Artikel untuk blog atau website, dengan metadata SEO dan GEO |

## Kredit

Graph serta pemisahan hubungan yang tertulis dan yang diduga berasal dari [Graphify](https://github.com/Graphify-Labs/graphify). kvmap menjalankannya sebagai perintah terpisah dan tidak memuat kodenya. Untuk pertanyaan tentang dokumen, atau graph interaktif, pakai Graphify langsung.

## Berkontribusi

Aturan kerja dan perintah test ada di [AGENTS.md](AGENTS.md). Bug dan ide masuk ke [issues](https://github.com/karsawave/kvmap/issues/new/choose). Perubahan per versi: [CHANGELOG.md](CHANGELOG.md).

## Lisensi

[MIT](LICENSE)
