# Skill Penurun Detektor AI (Akademik Bahasa Indonesia v1.4.1)

Repositori **Agent Skill** mandiri dari **Humaniz.AI** untuk menyunting ulang naskah akademik Bahasa Indonesia (skripsi, tesis, disertasi, artikel jurnal SINTA/Scopus, makalah, dan laporan penelitian) agar mengalir alami seperti tulisan peneliti manusia dan menurunkan pola deteksi AI, **tanpa perlu menjalankan aplikasi web maupun API Groq**.

Skill ini dirancang **generik lintas semua disiplin ilmu** (Kedokteran, Epidemiologi, Hukum, Ekonomi, Keuangan, Psikologi, Teknik, Pendidikan, Pertanian, Ilmu Sosial, dan Ilmu Komputer) sehingga tidak terpaku pada kosakata satu bidang tertentu.

---

## Ringkasan Cara Kerja (3-Pass Pipeline)

1. **Pass 1 (Fact Distillation):** Membongkar teks sumber menjadi catatan fakta atomik ringkas, membuang total gaya bahasa asli, pembuka klise (*"Di/Pada/Dalam era..."*), transisi/penutup kosong (*"Secara keseluruhan,"*, *"Secara umum,"*, *"Dengan demikian,"*, *"memberikan kontribusi yang berarti"*, *"menjadi fondasi bagi penelitian selanjutnya"*), sambil mengunci 100% angka, satuan, jumlah sampel, tabel/gambar, dan sitasi.
2. **Pass 2 (Human-Cadence Reconstruction):** Menulis ulang naskah dari nol hanya dari catatan fakta Pass 1 dengan *intra-paragraph reordering*, pemadatan paragraf metrik (2-3 kalimat) dan paragraf penutup (maksimal 2 kalimat lugas), kontras panjang kalimat (*Burstiness SD >= 5.5*, *Trigram Overlap < 30%*), penomoran berurut (`1., 2., 3.`), kepatuhan penuh EYD V lintas bidang, dan anti-halusinasi istilah.
3. **Pass 3 (Deterministic Guardrails):** Pembersihan otomatis simbol aneh/Unicode tersembunyi, spasi persen (`93,4%`), simbol kali (`640x640 px`), baris baru penomoran, koreksi imbuhan + kata asing (`di-training`, `di-hedging`, `di-screening`, `pra-processing`, `non-linear`, `non-retroactive`), konsistensi cetak miring EYD V (termasuk kata majemuk 2-4 bagian seperti *end-to-end*, *state-of-the-art*, *peer-to-peer*), serta ekspor Microsoft Word (`.docx`) dengan *italic* asli dan `List Number`.

---

## Kompatibilitas Platform

| Platform / AI | Metode Pasang | Perlu Terminal? | Pass 1 & 2 (AI) | Pass 3 Skrip Python & `.docx` |
| :--- | :--- | :---: | :---: | :---: |
| **Gemini Web / Desktop / HP** (`gemini.google.com`) | Gemini Gems (salin `prompts/GEMINI-GEM.md` sekali) | Tidak | Otomatis | Pemeriksaan mandiri oleh Gemini |
| **ChatGPT Web / Desktop** (`chatgpt.com`) | Custom GPT atau Custom Instructions | Tidak | Otomatis | Pemeriksaan mandiri oleh GPT |
| **Claude Web / Desktop** (`claude.ai`) | Claude Projects (Instructions + `SKILL.md`) | Tidak | Otomatis | Pemeriksaan mandiri oleh Claude |
| **Google Antigravity IDE** | Clone ke `.agents/skills/` atau folder global | Ya | Otomatis | Otomatis dijalankan agent |
| **Gemini CLI** | `npx skills add` atau clone ke folder skills | Ya | Otomatis | Otomatis dijalankan agent |
| **Claude Code** | `npx skills add` atau clone ke `.claude/skills/` | Ya | Otomatis | Otomatis dijalankan agent |
| **Cursor / Codex / Cline / Windsurf** | `npx skills add` atau clone ke folder skills | Ya | Otomatis | Otomatis dijalankan agent |
| **Terminal Python Lokal (Mandiri)** | `git clone` lalu jalankan `scripts/` langsung | Ya | Opsional | Penuh (100% Python stdlib + opsional `python-docx`) |

---

## Panduan Instalasi Detail per Platform

### A. Gemini Chatbot Web, Desktop, & HP (`gemini.google.com` via Gems)

Cocok untuk penggunaan sehari-hari tanpa coding. Setelah disimpan sekali, Anda **tidak perlu mengirim file ulang** di setiap percakapan baru.

1. Buka [gemini.google.com](https://gemini.google.com) dan login ke akun Google Anda.
2. Di sidebar kiri, buka **Gem Manager** (atau **Jelajahi Gem**), lalu klik **New Gem**.
3. Isi nama Gem, misalnya: `Humanizer Akademik ID`.
4. Buka berkas [`prompts/GEMINI-GEM.md`](prompts/GEMINI-GEM.md) di repositori ini, lalu salin seluruh isi di dalam blok kode.
5. Tempelkan ke kolom **Instructions** di Gem Manager.
6. *(Opsional)* Anda juga dapat mengunggah berkas [`SKILL.md`](SKILL.md) ke bagian **Knowledge** pada Gem tersebut sebagai referensi aturan lengkap.
7. Klik **Save**. Mulai saat itu, cukup buka Gem `Humanizer Akademik ID` (di desktop maupun aplikasi Gemini di HP), tempel paragraf naskah Anda, lalu kirim.

---

### B. ChatGPT (`chatgpt.com`) & Claude (`claude.ai`)

**Untuk ChatGPT (Custom GPT atau Custom Instructions):**
1. **Via Custom GPT (Plus/Team/Enterprise):** Buka *Explore GPTs* -> *Create* -> tab *Configure* -> tempel isi blok dari [`prompts/GEMINI-GEM.md`](prompts/GEMINI-GEM.md) ke kolom **Instructions** -> simpan (*Save*).
2. **Via Custom Instructions (Gratis/Umum):** Buka *Settings* -> *Personalization* -> *Custom Instructions* -> tempel ringkasan dari [`prompts/GEMINI-GEM.md`](prompts/GEMINI-GEM.md).

**Untuk Claude Projects (`claude.ai`):**
1. Buka menu **Projects** -> klik **Create Project** (misalnya `Humanizer Akademik ID`).
2. Klik **Set project instructions**, lalu tempel isi blok dari [`prompts/GEMINI-GEM.md`](prompts/GEMINI-GEM.md).
3. *(Opsional)* Tambahkan [`SKILL.md`](SKILL.md) ke bagian **Project knowledge**.
4. Semua chat baru di dalam project tersebut otomatis memakai aturan v1.4.1 tanpa perlu melampirkan file lagi.

---

### C. Gemini CLI, Claude Code, Cursor, & Codex (Otomatis via `npx skills`)

Jika Anda memakai agent berbasis CLI/IDE yang mendukung standar Agent Skills:

```bash
# 1. Pasang langsung dari GitHub
npx skills add tegarsatria632-svg/skill-penurun-detector-ai

# 2. Memperbarui skill jika ada rilis baru
npx skills update
```

Jika ingin memasang secara manual lewat `git clone`:

```bash
# Contoh untuk Claude Code (proyek aktif)
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .claude/skills/skill-penurun-detector-ai

# Contoh untuk Cursor (proyek aktif)
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .cursor/skills/skill-penurun-detector-ai
```

---

### D. Google Antigravity IDE

**Pasang per proyek (Workspace Skill, disarankan agar ikut tersimpan di proyek naskah Anda):**

*Windows PowerShell:*
```powershell
New-Item -ItemType Directory -Force -Path .agents\skills | Out-Null
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .agents\skills\skill-penurun-detector-ai
```

*macOS / Linux:*
```bash
mkdir -p .agents/skills
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .agents/skills/skill-penurun-detector-ai
```

**Pasang global (aktif untuk semua proyek di komputer Anda):**

*Windows PowerShell:*
```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\skills" | Out-Null
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git "$env:USERPROFILE\.gemini\config\skills\skill-penurun-detector-ai"
```

*macOS / Linux:*
```bash
mkdir -p ~/.gemini/config/skills
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git ~/.gemini/config/skills/skill-penurun-detector-ai
```

**Cara memperbarui di kemudian hari:**
```bash
git -C .agents/skills/skill-penurun-detector-ai pull origin main
```

---

## Panduan Cara Pakai di Chat AI

Setelah skill/Gem aktif, Anda bisa langsung menempel teks akademik dengan contoh perintah berikut:

1. **Mode Default (`Deep Anti-Detect 3-Pass`, untuk penurunan skor deteksi AI maksimal):**
   ```text
   Sunting teks akademik berikut agar natural dan bebas pola AI:

   [tempel paragraf skripsi / jurnal Anda di sini]
   ```

2. **Mengunci istilah teknis khusus secara manual:**
   ```text
   Sunting teks ini dengan mode Deep Anti-Detect.
   Kunci istilah berikut agar tidak berubah: Return on Equity, ultra vires, moral hazard, Tabel 3.1.

   [tempel teks Anda di sini]
   ```

3. **Memilih mode intensitas tertentu (`Ringan` atau `Standar Akademik`):**
   ```text
   Gunakan mode Ringan (perbaiki EYD V, imbuhan kata asing, dan klise ringan saja tanpa merombak urutan paragraf):

   [tempel teks Anda di sini]
   ```

4. **Meminta audit Pass 3 + ekspor Word `.docx` (khusus Antigravity / Gemini CLI / Claude Code / Cursor):**
   ```text
   Gunakan skill-penurun-detector-ai untuk menyunting file bab4_draf.txt, jalankan scripts/guardrails.py untuk verifikasi Burstiness dan overlap, lalu ekspor hasilnya ke bab4_final.docx.
   ```

---

## Panduan Penggunaan Skrip CLI Lokal (Pass 3 & Ekspor Word)

Skrip [`scripts/guardrails.py`](scripts/guardrails.py) memakai **100% pustaka standar Python (Python 3.10+)** tanpa perlu `pip install`. Hanya ekspor `.docx` yang membutuhkan `python-docx`.

### 1. Menyiapkan Lingkungan (Opsional untuk Ekspor `.docx`)

```bash
git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git
cd skill-penurun-detector-ai

# Hanya diperlukan jika ingin mengekspor ke format Microsoft Word (.docx)
pip install -r requirements.txt
```

### 2. Menjalankan Guardrails & Audit Kualitas (`scripts/guardrails.py`)

```bash
# Bersihkan draf dan bandingkan terhadap teks sumber + cetak laporan Quality Gate
python scripts/guardrails.py --source asli.txt --input draf.txt --output final.txt --report

# Tambahkan istilah terkunci manual (dipisahkan koma)
python scripts/guardrails.py --source asli.txt --input draf.txt --output final.txt --locked "Return on Equity,ultra vires" --report

# Hasilkan teks polos 100% bersih tanpa tanda bintang Markdown (*)
python scripts/guardrails.py --input draf.txt --output polos.txt --plain

# Keluarkan hasil audit lengkap dalam format JSON
python scripts/guardrails.py --source asli.txt --input draf.txt --json
```

**Daftar Opsi CLI `scripts/guardrails.py`:**

| Flag | Wajib | Fungsi |
| :--- | :---: | :--- |
| `--input <file>` | Ya | File teks hasil draf suntingan yang akan dibersihkan dan diaudit. |
| `--source <file>` | Tidak | File teks asli sebelum disunting (untuk menghitung `structure_change`, sinkronisasi entitas, dan deteksi halusinasi). |
| `--output <file>` | Tidak | Lokasi file keluaran hasil pembersihan (jika kosong, dicetak ke stdout). |
| `--locked "A,B"` | Tidak | Daftar istilah teknis tambahan yang dikunci (dipisahkan koma). |
| `--plain` | Tidak | Menghapus seluruh tanda `*` agar output berupa teks polos 100% bersih. |
| `--report` | Tidak | Menampilkan ringkasan metrik Quality Gate ke stderr. |
| `--json` | Tidak | Menampilkan seluruh hasil dan metrik dalam format JSON terstruktur. |

**Arti Laporan `[GATE]`:**
* `burstiness_sd`: Standar deviasi panjang kalimat dalam satuan kata (target ideal `>= 5.5`).
* `structure_change`: Persentase perubahan struktur (`100 - trigram_overlap_pct`, target ideal `>= 70%`).
* `unicode_cleaned`: Jumlah karakter Unicode tersembunyi, *smart quotes*, simbol `×`, atau spasi `%` yang dibersihkan.
* `entities`: Rasio entitas rujukan/satuan/kuantitas yang cocok 100% terhadap teks sumber.
* `rhetoric_leaks`: Jumlah klise AI yang masih terdeteksi (target `0`).
* `hallucinated`: Jumlah istilah terkunci yang tersisip berlebihan dibanding teks sumber (target `0`).
* `retry`: `True` jika disarankan mengulang Pass 2 agar *burstiness* atau perubahan struktur lebih tinggi.

### 3. Ekspor ke Microsoft Word (`.docx`) atau Teks Polos (`.txt`)

```bash
# Ekspor ke Word (.docx) dengan Times New Roman 12pt, spasi 1.5, italic asli tanpa '*', dan List Number asli
python scripts/export_docx.py --input final.txt --output hasil-final.docx --title "Bab IV Hasil dan Pembahasan"

# Ekspor ke teks polos (.txt) 100% bebas tanda bintang Markdown
python scripts/export_docx.py --input final.txt --output hasil-final.txt
```

---

## Prasyarat, Batasan, & Pengecualian

* **Prasyarat Lokal:** Python 3.10+ (wajib hanya jika menjalankan `scripts/` di terminal). Untuk Gemini Gems, ChatGPT, atau Claude Web tidak memerlukan instalasi apa pun di komputer.
* **Zona Pengecualian Mutlak:** Jangan menyunting redaksi butir kuesioner/angket tervalidasi, pasal kontrak/undang-undang harfiah, maupun teks kutipan langsung di dalam tanda petik.
* **Etika Akademik:** Skill ini membantu penyuntingan bahasa agar patuh EYD V, TBBBI, dan tidak kaku. Penulis tetap bertanggung jawab penuh atas keabsahan data, sitasi, dan substansi ilmiah naskah.

---

## Struktur Repositori

```text
skill-penurun-detector-ai/
├── SKILL.md                  # Definisi Agent Skill utama (standar SKILL.md v1.4.1)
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
