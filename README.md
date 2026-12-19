# Skill Penurun Detektor AI (Akademik Bahasa Indonesia v1.4.1)

**Agent Skill** dan kumpulan aturan penulisan serta penyuntingan naskah akademik Bahasa Indonesia (skripsi, tesis, disertasi, artikel jurnal SINTA/Scopus, makalah, dan laporan penelitian) yang dapat dipasang langsung pada berbagai AI.

Skill ini bekerja sejak kata pertama, baik saat **menulis naskah baru dari awal** maupun saat **menyunting ulang teks yang sudah ada**, agar tulisan mengalir alami seperti karya peneliti manusia, patuh penuh pada TBBBI dan EYD V, bebas klise khas AI, serta menurunkan pola deteksi AI lintas semua disiplin ilmu (Kedokteran, Epidemiologi, Hukum, Ekonomi, Keuangan, Psikologi, Teknik, Pendidikan, Pertanian, Ilmu Sosial, dan Ilmu Komputer).

---

## Ringkasan Cara Kerja

1. **Saat Menulis dari Awal:** AI langsung menerapkan gaya tulis peneliti manusia, ritme panjang kalimat yang bervariasi, kepatuhan EYD V untuk istilah asing lintas bidang, penomoran berurut, dan larangan mengarang angka empiris maupun sitasi fiktif.
2. **Saat Menyunting Teks (3-Pass Pipeline):**
   * **Pass 1 (Fact Distillation):** Membongkar teks sumber menjadi catatan fakta atomik ringkas, membuang gaya bahasa asli, pembuka klise, transisi/penutup kosong, serta kalimat rangkuman template, sambil menjaga 100% angka, satuan, jumlah sampel, label tabel/gambar, dan sitasi.
   * **Pass 2 (Human-Cadence Reconstruction):** Menulis ulang naskah dari nol hanya dari catatan fakta Pass 1 dengan pembalikan urutan informasi intra-paragraf, pemadatan paragraf bukti/metrik (2-3 kalimat) dan paragraf penutup (maksimal 2 kalimat lugas), variasi panjang kalimat (*Burstiness SD >= 5.5*, *Trigram Overlap < 30%*), penomoran berurut (`1., 2., 3.`), kepatuhan EYD V, dan anti-halusinasi istilah.
   * **Pass 3 (Deterministic Guardrails & Template Compliance):** Validasi dan pembersihan otomatis karakter Unicode tersembunyi, tanda baca ASCII, spasi persen, baris baru penomoran, konsistensi imbuhan + kata asing EYD V, cetak miring utuh tanpa memotong frasa ber-hyphen, serta inspeksi & ekspor Microsoft Word (`.docx`) yang mewarisi langsung spesifikasi template pengguna (ukuran kertas, margin, kolom, jenis/ukuran font, spasi, header/footer) beserta *italic* asli dan `List Number`.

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

### C. Instalasi via Terminal (Gemini CLI, Claude Code, Cursor, Codex, & Google Antigravity)

Bagian ini menjelaskan langkah instalasi lengkap dari awal di terminal (Windows PowerShell maupun macOS/Linux).

#### Langkah 0: Cek Prasyarat di Terminal

Buka terminal (**PowerShell** di Windows, atau **Terminal** di macOS/Linux) lalu pastikan alat berikut sudah tersedia:

```bash
# Cek Git (wajib untuk metode git clone)
git --version

# Cek Node.js & npx (wajib hanya untuk metode otomatis npx skills)
node --version
npx --version

# Cek Python 3.10+ (wajib untuk menjalankan skrip Pass 3 scripts/guardrails.py)
python --version
# Di macOS/Linux, gunakan: python3 --version
```

---

#### Metode 1 (Paling Cepat): Install Otomatis dengan `npx skills`

Mendukung **Gemini CLI, Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline**, dan agen kompatibel Agent Skills lainnya.

1. **Masuk ke folder proyek naskah/kode Anda** (lewati langkah ini jika ingin memasang secara global untuk semua proyek):
   ```powershell
   # Contoh di Windows PowerShell
   cd D:\folder-skripsi-anda
   ```
   ```bash
   # Contoh di macOS / Linux
   cd ~/folder-skripsi-anda
   ```

2. **Jalankan perintah instalasi skill:**
   ```bash
   npx skills add tegarsatria632-svg/skill-penurun-detector-ai
   ```
   *(Tambahkan `-g` di akhir perintah jika ingin langsung memasang ke level global untuk semua proyek: `npx skills add tegarsatria632-svg/skill-penurun-detector-ai -g`.)*

3. **Ikuti pilihan interaktif di terminal:**
   * Jika muncul pertanyaan `Ok to proceed? (y)`, ketik `y` lalu tekan `Enter`.
   * Pilih AI/IDE target yang Anda pakai (misalnya **Gemini CLI**, **Claude Code**, **Cursor**, **Antigravity**, atau **Codex**) memakai tombol panah dan `Space`, lalu tekan `Enter`.
   * Pilih cakupan instalasi: **Project** (hanya di folder saat ini) atau **Global** (aktif di semua folder).

4. **Verifikasi skill sudah terdaftar:**
   ```bash
   npx skills list
   ```
   Pastikan nama **`skill-penurun-detector-ai`** muncul di daftar.

5. **Mulai sesi chat baru** di AI/IDE Anda (skill baru dimuat saat sesi baru dimulai), lalu panggil dengan menempel naskah dan menuliskan: `"Gunakan skill-penurun-detector-ai untuk menyunting teks ini"`.

6. **Perintah update dan hapus (jika suatu saat dibutuhkan):**
   ```bash
   # Memperbarui ke versi terbaru dari GitHub
   npx skills update

   # Menghapus skill
   npx skills remove skill-penurun-detector-ai
   ```

---

#### Metode 2: Install Manual via `git clone` (Tanpa Node.js / `npx`)

Gunakan cara ini jika Anda tidak memasang Node.js atau ingin mengontrol lokasi foldernya sendiri.

**1. Masuk ke folder proyek Anda terlebih dahulu (untuk instalasi per proyek):**
```bash
cd /path/ke/proyek-anda
```

**2. Pilih perintah sesuai AI / IDE yang Anda gunakan:**

* **Google Antigravity IDE (Per Proyek -> `.agents/skills/`):**
  ```powershell
  # Windows PowerShell
  New-Item -ItemType Directory -Force -Path .agents\skills | Out-Null
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .agents\skills\skill-penurun-detector-ai
  ```
  ```bash
  # macOS / Linux
  mkdir -p .agents/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .agents/skills/skill-penurun-detector-ai
  ```

* **Google Antigravity IDE (Global -> berlaku di semua proyek):**
  ```powershell
  # Windows PowerShell
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\skills" | Out-Null
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git "$env:USERPROFILE\.gemini\config\skills\skill-penurun-detector-ai"
  ```
  ```bash
  # macOS / Linux
  mkdir -p ~/.gemini/config/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git ~/.gemini/config/skills/skill-penurun-detector-ai
  ```

* **Gemini CLI (Per Proyek `.gemini/skills/` atau Global `~/.gemini/skills/`):**
  ```powershell
  # Windows PowerShell (Global)
  New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\skills" | Out-Null
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git "$env:USERPROFILE\.gemini\skills\skill-penurun-detector-ai"
  ```
  ```bash
  # macOS / Linux (Global)
  mkdir -p ~/.gemini/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git ~/.gemini/skills/skill-penurun-detector-ai
  ```

* **Claude Code (Per Proyek `.claude/skills/` atau Global `~/.claude/skills/`):**
  ```bash
  # Per proyek
  mkdir -p .claude/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .claude/skills/skill-penurun-detector-ai
  ```

* **Cursor (Per Proyek `.cursor/skills/`):**
  ```bash
  mkdir -p .cursor/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git .cursor/skills/skill-penurun-detector-ai
  ```

* **Codex (Per Proyek `.agents/skills/` atau Global `~/.codex/skills/`):**
  ```bash
  mkdir -p ~/.codex/skills
  git clone https://github.com/tegarsatria632-svg/skill-penurun-detector-ai.git ~/.codex/skills/skill-penurun-detector-ai
  ```

**3. Verifikasi file & skrip sudah siap jalan:**
```powershell
# Windows PowerShell (sesuaikan path jika dipasang global/folder lain)
Test-Path .agents\skills\skill-penurun-detector-ai\SKILL.md
python .agents\skills\skill-penurun-detector-ai\scripts\guardrails.py --help
```
```bash
# macOS / Linux
ls -l .agents/skills/skill-penurun-detector-ai/SKILL.md
python3 .agents/skills/skill-penurun-detector-ai/scripts/guardrails.py --help
```
Jika `SKILL.md` ditemukan (`True`) dan bantuan CLI `guardrails.py` tampil tanpa galat, instalasi berhasil.

**4. (Opsional) Pasang `python-docx` jika ingin fitur ekspor Word (`.docx`):**
```bash
pip install -r .agents/skills/skill-penurun-detector-ai/requirements.txt
```

**5. Restart atau buka sesi chat baru di AI/IDE Anda** agar skill langsung terbaca.

**6. Cara update & uninstall (untuk metode `git clone`):**
```bash
# Update ke versi terbaru
git -C .agents/skills/skill-penurun-detector-ai pull origin main
```
```powershell
# Uninstall (Windows PowerShell)
Remove-Item -Recurse -Force .agents\skills\skill-penurun-detector-ai
```
```bash
# Uninstall (macOS / Linux)
rm -rf .agents/skills/skill-penurun-detector-ai
```

#### Troubleshooting Singkat di Terminal
* **Skill belum terdeteksi oleh AI setelah install:** Tutup sesi chat lama dan buka **sesi percakapan baru** (atau *Reload Window* di IDE), karena daftar skill hanya dipindai saat sesi dimulai.
* **`python` tidak dikenali di macOS/Linux:** Ganti `python` menjadi `python3` dan `pip` menjadi `pip3`.
* **`npx` gagal karena Node.js belum terpasang:** Gunakan **Metode 2 (`git clone`)** yang tidak memerlukan Node.js sama sekali.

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
   Kunci istilah berikut agar tidak berubah: [Istilah Teknis 1], [Istilah Teknis 2], [Rujukan Tabel/Gambar].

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
python scripts/guardrails.py --source asli.txt --input draf.txt --output final.txt --locked "Istilah Satu,Istilah Dua" --report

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

### 3. Ekspor ke Microsoft Word (`.docx`) Mengikuti Template atau Default

```bash
# Analisis format fisik sekaligus kerangka bagian, tabel, dan aturan isi template .docx pengguna
python scripts/export_docx.py --inspect-template template-kampus.docx

# Ekspor ke Word (.docx) dengan menerapkan langsung ukuran kertas, margin, kolom, styles, & header/footer dari template pengguna
python scripts/export_docx.py --input final.txt --template template-kampus.docx --output hasil-sesuai-template.docx

# Ekspor ke Word (.docx) tanpa template (default Times New Roman 12pt, spasi 1.5, margin 2.54 cm, italic asli, List Number)
python scripts/export_docx.py --input final.txt --output hasil-final.docx --title "Bab IV Hasil dan Pembahasan"

# Ekspor ke teks polos (.txt) 100% bebas tanda bintang Markdown
python scripts/export_docx.py --input final.txt --output hasil-final.txt
```

**Menyematkan Gambar & Tabel Asli Pengguna (`Insert Caption`) serta Heading & Daftar Isi Otomatis (`[TOC]`):**
Di dalam file teks masukan untuk `export_docx.py`, gunakan awalan `# `, `## `, `### ` untuk setiap Bab dan Subbab agar otomatis memakai style Word `Heading 1`, `Heading 2`, `Heading 3` (terbaca Daftar Isi otomatis), serta direktif berikut untuk Daftar Isi, gambar asli, dan tabel asli pengguna (style `Caption` + field `SEQ Gambar` / `SEQ Tabel`):

```text
[TOC]

# BAB I PENDAHULUAN
## 1.1 Latar Belakang

[TABLE: path/ke/tabel-asli.csv | Ringkasan hasil pengukuran]

[IMAGE: path/ke/gambar-asli.png | Grafik perbandingan hasil uji]
```
*(Untuk menyalin tabel dari file Word lampiran, gunakan `[TABLE: sumber.docx#1 | Judul tabel]`. Skrip menolak membuat gambar/tabel buatan jika file asli tidak ditemukan).*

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
