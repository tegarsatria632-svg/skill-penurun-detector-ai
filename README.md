# Skill Penurun Detektor AI (Akademik Bahasa Indonesia)

Repositori **Agent Skill** mandiri dari **Humaniz.AI v1.4** untuk menyunting naskah akademik Bahasa Indonesia (skripsi, tesis, disertasi, jurnal SINTA/Scopus, makalah, dan laporan penelitian) agar mengalir alami seperti tulisan peneliti manusia dan menurunkan pola deteksi AI, **tanpa perlu menjalankan web app maupun API Groq**.

Dirancang **generik lintas semua disiplin ilmu** (Kedokteran, Epidemiologi, Hukum, Ekonomi, Keuangan, Psikologi, Teknik, Pendidikan, Pertanian, Ilmu Sosial, dan Ilmu Komputer).

---

## Fitur Utama

* **3-Pass Deconstruction Pipeline:** Membongkar teks ke catatan fakta atomik (Pass 1), menulis ulang dari nol dengan *intra-paragraph reordering* dan variasi panjang kalimat ekstrem (*Burstiness SD >= 5.5*, *Trigram Overlap < 30%*) (Pass 2), lalu validasi deterministik (Pass 3).
* **Lintas Semua Kosakata & Bidang Ilmu:** Deteksi istilah asing, frasa *Title Case*, istilah ber-hyphen (*F1-score*, *chi-square*, *p-value*, *self-efficacy*, *cross-sectional*), dan imbuhan + kata asing (*di-training*, *di-screening*, *di-hedging*, *pra-processing*, *non-linear*, *non-retroactive*) berbasis morfologi dan kamus kata baku KBBI.
* **Nol Simbol Aneh & EYD V Presisi:** Menghapus *em-dash*, *en-dash*, *smart quotes*, *zero-width chars*, simbol `×` antar-angka (`640x640 px`), spasi ekstra persen (`93,4%`), serta memperbaiki bug *nested asterisk*.
* **Penomoran Wajib Berurut (`1., 2., 3.`):** Memisahkan item daftar ke baris baru secara otomatis dan merender `List Number` asli pada ekspor `.docx`.
* **Anti-Halusinasi & Integritas Data:** Menjaga 100% angka, satuan, jumlah sampel (`120 responden`, `250 emiten`), label `Tabel`/`Gambar`, sitasi, serta mencegah penyisipan istilah asing ke paragraf yang tidak menyebutnya.
* **Skrip Lokal Mandiri (Zero-Dependency Core):** `scripts/guardrails.py` berjalan dengan 100% pustaka standar Python (tanpa `pip install`), dan `scripts/export_docx.py` mengekspor ke Microsoft Word (`.docx`) dengan cetak miring asli tanpa tanda bintang `*`.

---

## Cara Pasang di Berbagai AI

### 1. Gemini Gems / ChatGPT Custom GPT / Claude Projects (Tanpa Terminal)
1. Buka berkas [`prompts/GEMINI-GEM.md`](prompts/GEMINI-GEM.md).
2. Salin isi blok instruksinya ke kolom **Instructions** di **Gemini Gems** (gemini.google.com -> *Gem Manager* -> *New Gem*), **ChatGPT Custom GPT**, atau **Claude Projects**.
3. Tempel teks akademik Anda langsung di chat untuk disunting.

### 2. Antigravity / Gemini CLI / Claude Code / Cursor / Codex (Agent Skill)
Pasang langsung dari GitHub:

```bash
# Via npx skills CLI (mendukung Claude Code, Cursor, Gemini CLI, Codex, dll.)
npx skills add tegarsatria632-svg/skill-penurun-detector-ai
```

Atau salin/clone langsung ke direktori skill proyek Anda:

```bash
# Untuk Antigravity / workspace skill (.agents/skills/)
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .agents/skills/skill-penurun-detector-ai
```

### 3. Penggunaan Skrip Pass 3 & Ekspor `.docx` di Terminal

```bash
# Jalankan guardrail deterministik & audit kualitas (100% Python stdlib)
python scripts/guardrails.py --source asli.txt --input draf.txt --output final.txt --report

# Hasilkan teks polos 100% bebas tanda bintang Markdown
python scripts/guardrails.py --input draf.txt --output polos.txt --plain

# Ekspor ke Microsoft Word (.docx) dengan cetak miring asli & List Number
pip install -r requirements.txt
python scripts/export_docx.py --input final.txt --output hasil-final.docx
```

---

## Struktur Repositori

```text
skill-penurun-detector-ai/
├── SKILL.md                  # Definisi Agent Skill utama (standar SKILL.md)
├── prompts/
│   └── GEMINI-GEM.md         # Instruksi siap tempel untuk Gemini Gems / ChatGPT / Claude
├── scripts/
│   ├── guardrails.py         # Guardrail Pass 3 & evaluator Burstiness/Overlap (Python stdlib)
│   └── export_docx.py        # Generator .docx (native italic + List Number) & .txt bersih
├── requirements.txt          # Dependensi opsional (python-docx untuk ekspor Word)
├── LICENSE                   # Lisensi MIT
└── README.md
```

---

## Lisensi

MIT License. Lihat [LICENSE](LICENSE).
