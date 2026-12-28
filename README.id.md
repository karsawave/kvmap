# kvmap

[English](README.md) · **Bahasa Indonesia**

kvmap (Karsa Wave Map) menunjukkan apa saja yang bisa terkena sebuah perbaikan. Beri nama fungsi, file, atau ID temuan dari laporan [kwav](https://github.com/karsawave/kwav), lalu kvmap menampilkan kode yang memakainya dan test yang menjangkaunya.

kvmap hanya membaca dan bekerja lokal. [Graphify](https://github.com/Graphify-Labs/graphify) mengurai kode di komputer Anda, tanpa LLM, dan petanya disimpan di `~/.cache/kvmap/`, di luar proyek.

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
/kwav peta                kode yang paling banyak dipakai
/kwav peta SEC-13         apa saja yang bisa terkena perbaikan sebuah temuan
/kwav peta src/api        pemakai sebuah folder, file, atau simbol
```

`/kvmap` juga bisa, begitu pula pertanyaan biasa: "apa yang rusak kalau total() diubah?" Skripnya bisa dijalankan sendiri:

```
python -I skills/kvmap/scripts/map.py <proyek> [--impact TARGET ...] [--depth N]
```

## Batasan

- Hanya kode. Dokumen dan gambar tidak dipetakan.
- Panggilan lewat route, template, dependency injection, atau string bisa terlewat, jadi nol pemakai bukan berarti tidak terpakai.
- Graphify melewatkan sebagian include dan panggilan level atas di PHP. File yang hanya menyebut nama target ditampilkan terpisah untuk dicek manual.
- Hubungan bertanda "(inferred)" adalah dugaan Graphify, bukan rujukan eksplisit di kode.

## Kredit

Graph serta pemisahan hubungan yang tertulis dan yang diduga berasal dari [Graphify](https://github.com/Graphify-Labs/graphify). kvmap menjalankannya sebagai perintah terpisah dan tidak memuat kodenya. Untuk pertanyaan tentang dokumen, atau graph interaktif, pakai Graphify langsung.

## Lisensi

[MIT](LICENSE)
