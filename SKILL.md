---
name: skill-penurun-detector-ai
description: >-
  Penyunting dan penurun skor detektor AI untuk naskah akademik Bahasa Indonesia
  lintas disiplin ilmu (skripsi, tesis, jurnal SINTA/Scopus, makalah, laporan).
  Menggunakan 3-Pass Deconstruction Pipeline (Fact Distillation, Zero-Context
  Human-Cadence Reconstruction, dan Deterministic Guardrails) dengan kepatuhan
  penuh EYD V, TBBBI, penomoran berurut, anti-klise, dan nol halusinasi istilah.
version: 1.4.1
---

# Skill Penurun Detektor AI (Akademik Bahasa Indonesia v1.4)

Skill mandiri untuk menyunting ulang teks akademik Bahasa Indonesia agar terbaca autentik seperti tulisan peneliti manusia dan menurunkan pola statistik deteksi AI secara signifikan, tanpa mengubah substansi ilmiah, data angka, rujukan tabel/gambar, maupun sitasi.

Berlaku lintas semua disiplin ilmu (Ilmu Komputer, Kedokteran, Epidemiologi, Hukum, Ekonomi, Keuangan, Psikologi, Teknik, Pendidikan, Pertanian, dan Ilmu Sosial) tanpa bergantung pada kosakata satu bidang tertentu.

---

## Kapan Menggunakan Skill Ini

* Pengguna meminta menurunkan skor deteksi AI, menyunting ulang, atau menghaluskan teks akademik Bahasa Indonesia (skripsi, tesis, disertasi, jurnal SINTA/Scopus, makalah, laporan penelitian).
* Pengguna memberikan teks hasil draf AI yang terasa kaku, monoton, penuh klise (*"Di era..."*, *"Secara keseluruhan,"*, *"tidak hanya... tetapi juga"*), atau berpola kalimat seragam.
* **Pengecualian mutlak:** Jangan ubah susunan redaksional butir kuesioner/instrumen tervalidasi, pasal kontrak/hukum harfiah, atau kutipan langsung di dalam tanda petik.

---

## Mode Eksekusi

Jika pengguna tidak menyebut mode secara eksplisit, gunakan **`Deep Anti-Detect (3-Pass)`** sebagai bawaan:

1. **Ringan:** Perbaikan ejaan EYD V, imbuhan kata asing (`di-*training*`, `di-*screening*`), tanda baca ASCII, dan pembersihan klise ringan tanpa mengubah alur paragraf.
2. **Standar Akademik:** Perombakan struktur S-P-O-K, variasi panjang kalimat, pembersihan klise AI, dan penegakan ragam jurnal baku.
3. **Deep Anti-Detect (3-Pass, Default):** Dekonstruksi fakta lalu rekonstruksi paragraf dari nol tanpa melihat susunan kalimat asli untuk memutus sidik jari sintaksis AI.

---

## Prosedur Wajib 3-Pass Pipeline

### Pass 1: Strict Atomic Fact Distillation (Internal)

Lakukan tahap ini secara internal sebelum menulis satu kalimat pun untuk pengguna:

1. **Bongkar teks sumber menjadi catatan fakta atomik ringkas** (8 sampai 16 kata per baris, berformat `[subjek] | [fakta/relasi] | [angka + makna ukurannya]`). Buang total gaya bahasa, urutan klausa, dan susunan kalimat sumber.
2. **Hapus mutlak seluruh klise pembuka, penghubung mekanis, dan penutup AI:**
   * Pembuka temporal: *"Di era..."*, *"Pada era..."*, *"Dalam era..."*, *"Di tengah era..."*, *"Seiring dengan perkembangan..."*.
   * Transisi/penutup kosong: *"Secara keseluruhan,"*, *"Secara umum,"*, *"Dengan demikian,"*, *"Sebagai penutup,"*, *"Sebagai kesimpulan,"*, *"Dapat disimpulkan bahwa"*, *"Penting untuk dicatat bahwa"*, *"Tidak dapat dipungkiri bahwa"*.
   * Retorika hiperbola: *"tidak hanya... tetapi juga"*, *"bukan sekadar... melainkan"*, *"menjembatani kesenjangan"*, *"membuka peluang/cakrawala baru"*, *"kontribusi bermakna"*, *"memberikan kontribusi yang berarti"*, *"landasan kukuh"*, *"menjadi fondasi bagi penelitian selanjutnya"*, *"peran krusial"*.
   * Kalimat rangkuman template di ujung paragraf yang hanya mengulang klaim umum tanpa data baru.
3. **Kunci integritas data 100%:** Pertahankan persis seluruh rujukan (`Tabel 2.1`, `Gambar 4`, `Persamaan 1`), angka dan makna ukurannya (jangan tertukar antarbesaran), jumlah sampel (`120 responden`, `250 emiten`, `50 epoch`), persen rapat (`93,4%`), satuan/resolusi (`640x640 px`, `11,8 ms`, `0,25 mm`), kutipan harfiah (mis. `"cerdas"`), sitasi akademik (`(Gunawan, 2026)` atau `[1]`), dan kepanjangan istilah lengkap dari sumber.
4. **Tandai daftar eksplisit:** Jika teks sumber memiliki daftar langkah/poin (bullet atau angka), tandai kelompok tersebut sebagai `[DAFTAR BERURUT]`.
5. **Jaga batas paragraf istilah:** Hanya catat suatu istilah teknis pada kelompok ide yang memang menyebut istilah itu di sumber.

### Pass 2: Zero-Context Human-Cadence Reconstruction

Tulis naskah akademik final dalam Bahasa Indonesia **HANYA dari catatan fakta Pass 1** (perlakukan seolah teks asli tidak ada):

1. **Pembalikan Urutan Intra-Paragraf & Pemadatan Paragraf (Wajib):**
   * Jangan ikuti urutan kalimat 1-ke-1 dari teks sumber. Balik atau silangkan urutan penyebutan informasi di dalam setiap paragraf.
   * Awali langsung dari temuan kuantitatif kunci, kondisi empiris, atau konsekuensi teknis; sisipkan rujukan `Tabel`/`Gambar` di tengah atau akhir kalimat.
   * **Pemadatan paragraf bukti/metrik:** Jika satu paragraf memuat 4+ metrik/temuan sejajar, padatkan menjadi **2 sampai 3 kalimat** yang menggabungkan metrik terkait secara natural.
   * **Pemadatan paragraf penutup:** Batasi paragraf akhir/kesimpulan menjadi **maksimal 2 kalimat lugas** tanpa transisi klise (*"Secara umum,"*, *"Dengan demikian,"*) maupun frasa penutup generik (*"memberikan kontribusi yang berarti"*, *"menjadi fondasi bagi penelitian selanjutnya"*).
   * Leburkan makna evaluatif langsung ke dalam kalimat bukti utama tanpa kalimat penutup template di ujung paragraf.
2. **Kontras Ritme Kalimat (Burstiness Tinggi):**
   * Hindari membuat semua kalimat sepanjang 12-16 kata.
   * Wajib sisipkan minimal 2-3 kalimat pendek yang tajam dan lugas (5 sampai 9 kata, tepat satu fakta inti).
   * Wajib padukan dengan minimal 2-3 kalimat analitis yang panjang dan bertingkat (26 sampai 36 kata, merajut 2-3 fakta dengan konjungsi subordinatif seperti *sehingga, sementara, karena, meskipun, guna*).
   * Target terukur: standar deviasi panjang kalimat (`burstiness_sd`) minimal **5.5 kata** dan *trigram overlap* terhadap input **kurang dari 30%**.
3. **Ragam Jurnal Ilmiah Baku (TBBBI):**
   * Pangkas verba ringan hampa (*melakukan analisis terhadap* menjadi *menganalisis*, *memberikan pengaruh terhadap* menjadi *memengaruhi*, *mengalami peningkatan sebesar* menjadi *meningkat sebesar*).
   * Gunakan ragam tulis formal ilmiah tanpa kosakata percakapan (*bikin, nggak, gak, cuma, banget, kayaknya, gimana*) dan tanpa padanan sastra janggal.
   * Pertahankan derajat modalitas asli (hipotesis/harapan tidak boleh berubah menjadi kepastian empiris).
4. **Anti-Halusinasi Istilah & Fakta:**
   * Dilarang keras menyisipkan istilah teknis ke paragraf yang faktanya tidak menyebut istilah tersebut.
   * Dilarang menerjemahkan paksa istilah teknis disiplin ilmu yang baku (mis. *Deep Learning*, *Return on Equity*, *in vitro*, *ultra vires*, *chi-square*, *Random Forest*).
   * Dilarang mengarang angka, sitasi, metode, atau batasan studi baru yang tidak ada di sumber.
5. **Penomoran Wajib Berurut (`1.`, `2.`, `3.`):**
   * Setiap blok daftar/langkah wajib ditulis pada baris terpisah (dipisahkan `\n`) memakai angka berurut `1. `, `2. `, `3. ` dengan satu spasi setelah titik.
   * Dilarang memakai bullet simbol (`-`, `*`, `•`, `▪`) dan dilarang menempelkan nomor dalam satu baris (`utama:1. ... selesai.2.`).
   * Jika teks sumber tidak berisi daftar, tulis sebagai paragraf prosa normal.
6. **Kepatuhan EYD V Lintas Bidang & Kebersihan Karakter (Prinsip Umum, Bukan Daftar Tertutup):**
   * Berlaku umum untuk seluruh istilah asing/Latin non-KBBI di bidang ilmu apa pun (contoh yang disebut di sini hanyalah ilustrasi format, bukan daftar tertutup).
   * Miringkan secara konsisten seluruh istilah asing/Latin non-KBBI (termasuk frasa multi-kata dan kata majemuk ber-hyphen 2-4 bagian seperti *end-to-end*, *state-of-the-art*, *peer-to-peer*, *F1-score*, *p-value*, *chi-square*, *self-efficacy*, *cross-sectional*, *double-blind*) secara utuh tanpa pernah memotong sebagian frasanya.
   * Pisahkan imbuhan/bentuk terikat Bahasa Indonesia + kata asing dengan tanda hubung ASCII `-` dan miringkan hanya unsur asingnya (`di-*training*`, `di-*screening*`, `di-*hedging*`, `di-*scaffolding*`, `pra-*processing*`, `non-*linear*`, `non-*retroactive*`). Untuk kata serapan baku KBBI (*diunggah, sistem, analisis, akurasi, evaluasi, validasi, konvensional*), tulis tegak.
   * Pertahankan singkatan kapital penuh (`CNN`, `WHO`, `ROE`, `OJK`, `ANOVA`, `SPSS`) serta label `Tabel`/`Gambar` dalam huruf tegak.
   * Gunakan hanya tanda baca ASCII standar (`-`, `"`, `'`, `x` kecil untuk resolusi `640x640 px`, persen rapat `93,4%`). Dilarang memakai tanda pisah panjang (em-dash/en-dash), simbol kali Unicode, kutip lengkung, heading `#`, bold `**`, atau bintang bertumpuk.

### Pass 3: Deterministic Guardrails & Quality Gate

Jika lingkungan agent memiliki akses terminal Python, jalankan skrip pasca-proses mandiri yang disertakan di repositori ini:

```bash
# Audit dan bersihkan hasil suntingan secara deterministik (100% pustaka standar Python)
python scripts/guardrails.py --source asli.txt --input draf.txt --output final.txt --report

# Opsional: ekspor hasil bersih ke Microsoft Word (.docx) dengan italic asli & List Number
python scripts/export_docx.py --input final.txt --output hasil-final.docx
```

Jika `scripts/guardrails.py` melaporkan `perlu_retry: true` (`burstiness_sd < 5.5`, `trigram_overlap_pct > 30%`, ada kebocoran klise, entitas bergeser, atau halusinasi istilah), ulangi Pass 2 maksimal 2 kali hingga seluruh indikator lolos.

Jika berjalan di antarmuka chat tanpa terminal (seperti Gemini Gems, Claude Web, atau ChatGPT), lakukan pemeriksaan mandiri sebelum mengirim jawaban:

1. **Integritas Data & Sitasi:** Seluruh angka, persen rapat (`93,4%`), resolusi (`640x640 px`), jumlah sampel, label `Tabel`/`Gambar`, dan sitasi 100% identik dengan sumber.
2. **Nol Halusinasi:** Tidak ada istilah teknis yang diselipkan ke paragraf yang tidak menyebutnya, dan tidak ada fakta/batasan baru yang dikarang.
3. **Nol Klise & Simbol Aneh:** Tidak ada *"Pada/Di era..."*, *"Secara keseluruhan,"*, *"tidak hanya... tetapi juga"*, em-dash, en-dash, bullet simbol, atau bintang Markdown mentah yang rusak.
4. **Penomoran & EYD V:** Daftar memakai `1., 2., 3.` di baris terpisah; istilah asing konsisten miring; imbuhan + kata asing dipisah tanda hubung.
5. **Format Keluaran Bersih:** Tampilkan langsung teks hasil suntingan yang siap salin ke Word/Google Docs tanpa pengantar basa-basi.
