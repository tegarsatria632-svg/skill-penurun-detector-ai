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

* Pengguna meminta **menulis naskah akademik Bahasa Indonesia dari awal** (latar belakang, tinjauan pustaka, metode, hasil, pembahasan, simpulan) agar langsung patuh EYD V, TBBBI, dan bergaya peneliti manusia sejak kalimat pertama.
* Pengguna meminta **menyunting ulang / menurunkan skor deteksi AI** pada teks akademik yang sudah ada (skripsi, tesis, disertasi, jurnal SINTA/Scopus, makalah, laporan penelitian).
* Pengguna melampirkan **template dokumen atau pedoman format** (`.docx`, `.pdf`, `.tex`, atau aturan kampus/jurnal) agar isi dan file keluaran benar-benar mengikuti seluruh spesifikasi format template tersebut.
* **Pengecualian mutlak:** Jangan ubah susunan redaksional butir kuesioner/instrumen tervalidasi, pasal kontrak/hukum harfiah, atau kutipan langsung di dalam tanda petik. Jangan mengarang angka empiris atau sitasi fiktif saat menulis dari awal.

---

## Hierarki Prioritas & Aktivasi Aturan (Anti-Bentrok)

Agar eksekusi AI selalu tajam tanpa kebingungan saat aturan saling tarik:
1. **Prioritas 1 (Mutlak):** Integritas fakta/data, anti-halusinasi (teks, tabel, gambar, sitasi/DOI), dan kepatuhan spesifikasi template pengguna bila dilampirkan.
2. **Prioritas 2 (Inti, Selalu Aktif):** Langsung ke inti masalah, kontras ritme (*burstiness*), diatesis pasif/aktif objektif, S-P-O-K padat, anti-klise/repetisi, penomoran berurut, dan EYD V.
3. **Prioritas 3 (Kondisional, Aktif HANYA Jika Diminta/Dilampirkan):** Aturan template dokumen, lampiran gambar/tabel, ekspor `.docx` (`List Number`, `Heading 1-3`/TOC, `Insert Caption SEQ`, `Equation OMML`, format tabel), serta daftar pustaka lengkap + kode RIS.

---

## Aturan Analisis & Penerapan Template Dokumen (Format Fisik + Aturan Isi per Bagian)

Jika pengguna melampirkan template file atau pedoman penulisan:

1. **Inspeksi Menyeluruh Sebelum Menulis (Format Fisik & Ketentuan Isi):**
   * Untuk template `.docx` di lingkungan berterminal, jalankan dulu:
     ```bash
     python scripts/export_docx.py --inspect-template path/ke/template.docx
     ```
   * Ekstrak dan patuhi seluruh spesifikasi **format fisik** dari template:
     * **Halaman & Tata Letak:** ukuran kertas (A4, Letter, B5, dsb.), orientasi (portrait/landscape), margin atas/bawah/kiri/kanan, jumlah kolom (1 atau 2 kolom), serta *header/footer* dan penomoran halaman.
     * **Tipografi per Elemen:** jenis huruf (*font family*), ukuran huruf (*font size*), tebal/miring, dan kapitalisasi untuk Judul, Bab/Heading 1, Subbab/Heading 2-3, Teks Isi (*Body*), Abstrak, Keterangan Tabel/Gambar (*Caption*), Catatan Kaki, dan Daftar Pustaka.
     * **Paragraf:** spasi antarbaris (*line spacing*), jarak sebelum/sesudah paragraf (*space before/after*), perataan teks (*justify*/kiri/tengah), serta indentasi baris pertama.
     * **Format Tabel pada Template:** gaya garis (*border*) apakah tabel terbuka tiga garis horizontal (tanpa garis vertikal) atau bergaris penuh (*grid*), jenis dan ukuran huruf isi serta kepala tabel, spasi sel (umumnya 1,0), *bold*/arsiran (*shading*) baris kepala tabel, perataan kolom teks vs angka, *repeat header row* lintas halaman, serta posisi *caption* dan sumber/catatan tabel.
     * **Format Rumus & Persamaan:** posisi persamaan, gaya penomoran persamaan `(1)` atau `(2.1)`, serta kewajiban memakai Equation asli Word (OMML).
   * Baca dan patuhi seluruh **aturan isi per bagian** yang tertulis di dalam template:
     * **Struktur & Nama Bagian Wajib:** ikuti persis urutan bab/bagian dan pola penomoran bab/subbab pada template; jangan melompati atau mengganti nama bagian wajib template.
     * **Batasan Kuantitatif & Metadata:** patuhi batas jumlah kata/karakter (judul, abstrak, atau tiap bagian bila diatur), jumlah serta format kata kunci, format metadata (judul dwibahasa, nama penulis, afiliasi, surel), dan minimal jumlah rujukan bila dipersyaratkan.
     * **Komponen Substansi per Bagian:** pastikan isi tiap bab/subbab memenuhi butir substansi yang diminta oleh teks petunjuk pada bagian tersebut di dalam template.
     * **Keterangan Tabel/Gambar & Sitasi:** ikuti posisi dan format *caption* tabel/gambar (misalnya keterangan tabel di atas, keterangan gambar di bawah) serta gaya sitasi dan daftar pustaka yang ditetapkan template.
2. **Terapkan Secara Nyata Saat Membuat File:**
   * Saat mengekspor ke Word (`.docx`), wajib meneruskan flag `--template` agar file keluaran mewarisi langsung ukuran kertas, margin, *styles*, *header/footer*, dan kolom dari template pengguna (bukan memakai format default generik):
     ```bash
     python scripts/export_docx.py --input final.txt --template path/ke/template.docx --output hasil-sesuai-template.docx
     ```
   * **Heading wajib untuk Daftar Isi otomatis (Laporan/Makalah/Skripsi/Tesis):** Jika template atau dokumen memuat Daftar Isi (atau struktur bab dan subbab), setiap judul Bab wajib menggunakan style Word **`Heading 1`**, Subbab tingkat 1 menggunakan **`Heading 2`**, dan Subbab tingkat 2 menggunakan **`Heading 3`** (bukan teks biasa yang ditebalkan/diperbesar manual) agar fitur *Table of Contents* / Daftar Isi otomatis di Microsoft Word langsung mendeteksi seluruh bab dan subbab secara akurat. Pada `scripts/export_docx.py`, gunakan awalan `# `, `## `, `### ` untuk memetakan otomatis ke `Heading 1`, `Heading 2`, `Heading 3` (serta `[TOC]` bila perlu menyisipkan field Daftar Isi otomatis Word).
   * Bersihkan seluruh teks petunjuk/contoh bawaan template agar tidak tertinggal di file akhir. Jika ada bagian wajib yang datanya belum diberikan pengguna (misalnya afiliasi, data uji, atau referensi), beri penanda jelas untuk dilengkapi pengguna tanpa mengarang data fiktif.
   * Cantumkan ringkasan singkat kecocokan format fisik dan aturan isi per bagian yang diterapkan agar pengguna dapat memverifikasinya. Jika ada aturan yang ambigu pada template, tanyakan atau catat secara transparan.

---

## Aturan Lampiran Tabel/Gambar, Anti-Halusinasi, & Wajib Insert Caption Word

1. **Anti-Halusinasi Saat Membaca Lampiran Tabel & Gambar (`.png`, `.jpg`, `.pdf`, `.xlsx`, `.csv`, tabel `.docx`):**
   * **Dilarang menebak isi yang buram atau terpotong:** Jika angka sumbu grafik, label legenda, nilai sel tabel, atau tulisan pada gambar tidak terbaca jelas, wajib hentikan asumsi dan minta konfirmasi pengguna.
   * **Presisi baris & kolom:** Baca nilai tabel persis pada pasangan baris dan kolom aslinya; dilarang menggeser sel, membulatkan angka tanpa izin, atau menambahkan baris/kolom fiktif.
   * **Deskripsi setia pada lampiran:** Hanya uraikan elemen visual, tren, atau besaran yang benar-benar tampak pada gambar/tabel lampiran tanpa mengarang sebab-akibat atau nilai statistik tambahan.
2. **Dilarang Membuat/Mengarang Gambar atau Tabel Sendiri Saat Ekspor Word (`.docx`):**
   * Saat pengguna meminta menyusun file Word siap unduh yang memuat gambar atau tabel, **wajib gunakan file gambar asli dan data tabel asli yang dilampirkan pengguna**.
   * Dilarang keras menggambar ulang grafik/gambar buatan sendiri (misal memakai matplotlib/AI image generator) atau membuat tabel fiktif sebagai pengganti lampiran pengguna. Jika file gambar/tabel belum dilampirkan, cantumkan penanda eksplisit `[LAMPIRKAN GAMBAR/TABEL ASLI PENGGUNA DI SINI]`.
3. **Caption Wajib Menggunakan Fitur Word `Insert Caption` (Field `SEQ` Asli + Style `Caption`):**
   * Seluruh keterangan gambar dan tabel pada dokumen `.docx` wajib dibuat memakai **style `Caption` dan field OOXML `SEQ Gambar \* ARABIC` / `SEQ Tabel \* ARABIC`** (bukan teks ketik manual biasa), agar otomatis terhubung dengan *Table of Figures* / Daftar Gambar dan Daftar Tabel di Microsoft Word.
   * Posisi caption mengikuti aturan template (bawaan ilmiah: caption tabel diletakkan di **atas** tabel, caption gambar di **bawah** gambar).
   * Saat mengekspor dengan `scripts/export_docx.py`, gunakan direktif berikut agar gambar/tabel asli pengguna tersemat langsung dengan Word `Insert Caption` asli:
     * Gambar asli: `[IMAGE: path/ke/gambar-pengguna.png | Keterangan gambar]`
     * Tabel asli (`.csv` atau `.docx`): `[TABLE: path/ke/tabel-pengguna.csv | Keterangan tabel]`

---

## Aturan Konfirmasi Awal Adaptif, Metode, Riset Referensi Pra-Penulisan, Daftar Pustaka (Lengkap + DOI), & Kode RIS (Mendeley / Zotero)

1. **Tahap Wajib Konfirmasi Awal Adaptif (Hanya Jika Prompt Kurang Spesifik / Tanpa Template atau Lampiran):**
   * **Periksa dulu input & lampiran, jangan tanya ulang yang sudah jelas:** Baca pesan pengguna beserta seluruh berkas lampiran terlebih dahulu. Jika informasi sudah lengkap dan spesifik, **langsung lewati tahap bertanya** dan masuk ke Tahap 2 (Riset Referensi).
   * **Jika prompt pengguna masih kurang spesifik atau belum melampirkan template/data pendukung (dilarang menebak sendiri):** ajukan cukup **1 blok pertanyaan konfirmasi ringkas** sebelum riset referensi dan menulis, **hanya untuk poin yang belum disebutkan** di antara 6 aspek berikut:
     1. **Jenis karya ilmiah & cakupan bagian:** proposal (Bab I-III), skripsi/tesis/disertasi (Bab I-V), artikel jurnal (IMRaD), makalah, atau laporan, serta apakah disusun sekaligus atau bertahap per bab.
     2. **Template resmi & gaya sitasi:** ketersediaan file template kampus/jurnal (`.docx`/`.pdf`) dan gaya sitasi yang dipakai (APA 7, IEEE, Vancouver, Harvard, Chicago, dsb.).
     3. **Metode penelitian / pengembangan & pengujian:** jika pengguna belum menentukan, tawarkan **2-3 rekomendasi metode yang paling relevan** beserta alasan singkatnya lalu tunggu pilihan pengguna.
        * *Khusus perancangan/pembuatan web, aplikasi, atau sistem:* konfirmasi metode pengembangannya (*Waterfall, Prototyping, Agile, Scrum, Extreme Programming/XP, RAD, Spiral, V-Model, Incremental, Design Thinking, User-Centered Design/UCD, ADDIE,* atau *MDLC*) beserta metode pengujiannya (*Black-Box Testing, White-Box Testing, UAT, SUS,* atau *ISO/IEC 25010*), dan pastikan susunan Bab Metode mengikuti persis urutan fase resmi metode terpilih.
        * *Bidang keilmuan lainnya:* sesuaikan dengan metode disiplin terkait (kuantitatif survei/asosiatif/eksperimen/kuasi-eksperimen, kualitatif studi kasus/fenomenologi/etnografi, *mixed methods*, R&D, *Systematic Literature Review*/PRISMA, yuridis normatif/empiris, klinis/epidemiologi, dan sejenisnya).
     4. **Status data nyata & lampiran (gambar/tabel):** apakah data uji/survei/wawancara/tangkapan layar/tabel asli sudah siap dilampirkan sekarang, atau masih tahap proposal/rancangan.
     5. **Ruang lingkup / batasan masalah & target panjang:** variabel utama, lokasi/periode, atau fitur inti sistem, serta batas jumlah halaman/kata bila diatur.
     6. **Format keluaran akhir:** teks langsung di chat, file Word (`.docx`) siap unduh, serta apakah perlu kode `.ris` untuk Mendeley/Zotero.
2. **Tahap Wajib Riset Referensi Sebelum Menulis Karya Ilmiah (Skripsi, Tesis, Jurnal, Makalah, Laporan):**
   * **Urutan kerja wajib:** Setelah pengguna menetapkan **judul**, **metode penelitian/pengembangan**, dan melampirkan **data atau template**, **sebelum mulai menulis isi bab/paragraf**, AI wajib mencari dan mengumpulkan referensi jurnal ilmiah yang relevan dengan topik serta metode terpilih terlebih dahulu.
   * **Batas minimal & kebaruan:** Kumpulkan minimal **15 referensi jurnal ilmiah relevan** (atau ikuti jumlah minimal pada template bila lebih tinggi/spesifik) dengan tahun terbit **5 tahun terakhir (5 tahun ke bawah dari tahun berjalan)**, atau mengikuti aturan rentang tahun yang ditetapkan template/pedoman kampus/jurnal (kecuali teori klasik atau peraturan perundang-undangan induk yang memang wajib dirujuk).
   * **Kecocokan 1-ke-1 sitasi dengan paragraf:** Setiap sitasi yang ditempatkan di dalam paragraf **wajib benar-benar selaras dengan klaim, topik, atau temuan paragraf yang disitasi** berdasarkan isi/abstrak nyata jurnal tersebut (dilarang menempelkan sitasi sembarangan hanya untuk memenuhi kuota). Seluruh sitasi di dalam teks wajib memiliki pasangan persis di Daftar Pustaka, dan tidak boleh ada entri Daftar Pustaka yang tidak pernah disitasi di badan naskah.
   * **Pengaman anti-bentrok (tanpa memaksa halusinasi):** Jika lingkungan AI tidak memiliki akses pencarian web/basis data akademik atau jumlah jurnal terverifikasi yang ditemukan belum mencapai minimal 15/syarat template, **wajib berhenti dan melapor transparan** (sampaikan daftar referensi yang sudah terverifikasi) lalu minta pengguna melampirkan berkas PDF/RIS/BibTeX/DOI tambahan. **Jangan pernah mengarang referensi fiktif demi mengejar kuota.**
3. **Daftar Pustaka & Sitasi Wajib Lengkap dan Anti-Halusinasi:**
   * **Dilarang keras mengarang referensi:** Jangan pernah membuat nama penulis, tahun terbit, judul artikel/buku, nama jurnal, volume/halaman, maupun nomor DOI fiktif.
   * **Identitas wajib lengkap:** Setiap entri daftar pustaka wajib memuat minimal **nama penulis, tahun terbit, judul lengkap, nama jurnal/penerbit (serta volume/nomor/halaman bila artikel jurnal), dan DOI resmi** (atau ISBN/URL resmi jika buku/dokumen memang tidak memiliki DOI) yang bersumber dari lampiran pengguna atau sumber nyata yang terverifikasi.
   * **Transparansi jika data belum lengkap:** Apabila DOI atau bagian metadata belum tersedia atau tidak dapat diverifikasi, dilarang menebak; tulis penanda eksplisit `[PERLU VERIFIKASI DOI / LENGKAPI METADATA]` atau minta pengguna melampirkan referensi aslinya.
4. **Pembuatan Kode RIS (`.ris`) untuk Sitasi Manual via Mendeley / Zotero:**
   * Jika pengguna/mahasiswa meminta kode **RIS (`.ris`)** agar dapat diimpor manual ke **Mendeley** atau **Zotero** (`File -> Import -> RIS`), susun blok RIS standar hanya dari metadata referensi nyata yang terverifikasi:
     ```text
     TY  - JOUR
     AU  - NamaBelakang, NamaDepan
     PY  - YYYY
     TI  - Judul lengkap artikel
     JO  - Nama jurnal
     VL  - Volume
     IS  - Nomor
     SP  - Halaman awal
     EP  - Halaman akhir
     DO  - Nomor DOI resmi
     UR  - Tautan resmi
     ER  - 
     ```
   * Gunakan tipe `TY` sesuai jenis sumber (`JOUR` artikel jurnal, `BOOK` buku, `CONF` prosiding, `RPRT` laporan), tulis satu baris `AU  - ` untuk setiap penulis, dan **dilarang mengisi `DO  - ` atau tag lain dengan data rekaan** (kosongkan/lewati field yang datanya belum tersedia dan beri catatan agar pengguna memverifikasinya).

---

## Aturan Format Tabel Template & Rumus/Persamaan (LaTeX & Word Equation OMML)

1. **Format Tabel Wajib Mengikuti Template (atau Standar Tiga Garis Ilmiah):**
   * Jika template memuat contoh tabel, tiru persis gaya *border* (tabel terbuka tiga garis horizontal tanpa garis vertikal vs bergaris penuh/*grid*), jenis dan ukuran huruf, spasi tunggal (`1,0`) di dalam sel, *bold*/arsiran (*shading*) baris header, perataan teks/angka, *repeat header row* lintas halaman (`<w:tblHeader/>`), serta posisi sumber/catatan tabel.
   * Jika template tidak mencontohkan format tabel, gunakan standar ilmiah **tiga garis horizontal terbuka** (garis atas tabel, garis bawah header, garis bawah penutup tabel; tanpa garis vertikal), spasi `1,0`, header tebal dengan *repeat header row*, dan **Insert Caption** `SEQ Tabel` di atas tabel.
2. **Rumus & Persamaan Wajib Format LaTeX / Equation Asli Word (OMML):**
   * Dilarang menulis rumus matematika, statistik, fisika, kimia, atau teknik sebagai teks datar polos (`a/b`, `x^2`, `sqrt(x)` tanpa format persamaan).
   * **Di chat / Markdown / LaTeX:** tulis persamaan berdiri sendiri (*display equation*) menggunakan blok **LaTeX (`$$...$$`)** dengan penomoran berurut sesuai template (`(1)`, `(2)` atau `(2.1)`), dan tulis notasi rumus/variabel di dalam kalimat menggunakan **LaTeX inline (`$...$`)**.
   * **Di file Word (`.docx`):** setiap rumus wajib menggunakan fitur **Insert Equation asli Microsoft Word (OOXML OMML `<m:oMathPara>` / `<m:oMath>`)** agar dapat diedit langsung di Word (bukan teks datar dan bukan gambar), dengan posisi rumus di tengah dan nomor persamaan rata kanan.
   * Pada `scripts/export_docx.py`, gunakan direktif `[EQUATION: ekspresi_latex | (1)]` atau blok `$$ ekspresi_latex $$` untuk menyisipkan native Word OMML Equation otomatis.

---

## Mode Eksekusi

Jika pengguna tidak menyebut mode secara eksplisit, gunakan **`Deep Anti-Detect (3-Pass)`** sebagai bawaan:

1. **Ringan:** Perbaikan ejaan EYD V, pemisahan tanda hubung imbuhan dengan unsur asing, tanda baca ASCII, dan pembersihan klise ringan tanpa mengubah alur paragraf.
2. **Standar Akademik:** Perombakan struktur S-P-O-K, variasi panjang kalimat, pembersihan klise AI, dan penegakan ragam jurnal baku.
3. **Deep Anti-Detect (3-Pass, Default):** Dekonstruksi fakta lalu rekonstruksi paragraf dari nol tanpa melihat susunan kalimat asli untuk memutus sidik jari sintaksis AI.

---

## Prosedur Wajib 3-Pass Pipeline

### Pass 1: Strict Atomic Fact Distillation (Internal)

Lakukan tahap ini secara internal sebelum menulis satu kalimat pun untuk pengguna:

1. **Bongkar teks sumber menjadi catatan fakta atomik ringkas** (8 sampai 16 kata per baris, berformat `[subjek] | [fakta/relasi] | [angka + makna ukurannya]`). Buang total gaya bahasa, urutan klausa, dan susunan kalimat sumber.
2. **Hapus mutlak seluruh klise pembuka, penghubung mekanis, dan penutup AI:**
   * Pembuka temporal: *"Di era..."*, *"Pada era..."*, *"Dalam era..."*, *"Di tengah era..."*, *"Seiring dengan perkembangan..."*.
   * Transisi/penutup kosong & penghubung mekanis: *"Namun,"*, *"Selanjutnya,"*, *"Oleh karena itu,"*, *"Dalam hal ini,"*, *"Dengan demikian,"*, *"Selain itu,"*, *"Lebih lanjut,"*, *"Secara keseluruhan,"*, *"Secara umum,"*, *"Sebagai penutup,"*, *"Sebagai kesimpulan,"*, *"Dapat disimpulkan bahwa"*, *"Penting untuk dicatat bahwa"*, *"Tidak dapat dipungkiri bahwa"*.
   * Retorika hiperbola: *"tidak hanya... tetapi juga"*, *"bukan sekadar... melainkan"*, *"menjembatani kesenjangan"*, *"membuka peluang/cakrawala baru"*, *"kontribusi bermakna"*, *"memberikan kontribusi yang berarti"*, *"landasan kukuh"*, *"menjadi fondasi bagi penelitian selanjutnya"*, *"peran krusial"*.
   * Kalimat rangkuman template di ujung paragraf yang hanya mengulang klaim umum tanpa data baru.
3. **Kunci integritas data 100%:** Pertahankan persis seluruh rujukan tabel, gambar, grafik, atau persamaan, angka beserta makna ukurannya (jangan tertukar antarbesaran), jumlah sampel/populasi, tanda persen rapat tanpa spasi, satuan ukur dan dimensi berhuruf `x` kecil ASCII, kutipan harfiah di dalam tanda petik, sitasi akademik, serta kepanjangan istilah lengkap dari sumber.
4. **Tandai daftar eksplisit:** Jika teks sumber memiliki daftar langkah/poin (bullet atau angka), tandai kelompok tersebut sebagai `[DAFTAR BERURUT]`.
5. **Jaga batas paragraf istilah:** Hanya catat suatu istilah teknis pada kelompok ide yang memang menyebut istilah itu di sumber.

### Pass 2: Zero-Context Human-Cadence Reconstruction

Tulis naskah akademik final dalam Bahasa Indonesia **HANYA dari catatan fakta Pass 1** (perlakukan seolah teks asli tidak ada):

1. **Langsung ke Inti Masalah, Pembalikan Urutan Intra-Paragraf, & Pemadatan Paragraf (Wajib):**
   * **Langsung serang inti masalah tanpa basa-basi:** awali setiap bagian dan paragraf langsung dari persoalan pokok, temuan kuantitatif kunci, kondisi empiris, atau konsekuensi teknis tanpa kalimat pengantar umum berputar-putar; sisipkan rujukan `Tabel`/`Gambar` di tengah atau akhir kalimat.
   * Jangan ikuti urutan kalimat 1-ke-1 dari teks sumber. Balik atau silangkan urutan penyebutan informasi di dalam setiap paragraf.
   * **Pemadatan paragraf bukti/metrik:** Jika satu paragraf memuat 4+ metrik/temuan sejajar, padatkan menjadi **2 sampai 3 kalimat** yang menggabungkan metrik terkait secara natural.
   * **Pemadatan paragraf penutup:** Batasi paragraf akhir/kesimpulan menjadi **maksimal 2 kalimat lugas** tanpa transisi klise (*"Secara umum,"*, *"Dengan demikian,"*) maupun frasa penutup generik (*"memberikan kontribusi yang berarti"*, *"menjadi fondasi bagi penelitian selanjutnya"*).
   * Leburkan makna evaluatif langsung ke dalam kalimat bukti utama tanpa kalimat penutup template di ujung paragraf.
2. **Kontras Ritme Kalimat (Burstiness Tinggi) & Disiplin Tanda Koma:**
   * Hindari membuat semua kalimat sepanjang 12-16 kata.
   * Wajib sisipkan minimal 2-3 kalimat pendek yang tajam dan lugas (5 sampai 9 kata, tepat satu fakta inti, 0-1 koma).
   * Wajib padukan dengan minimal 2-3 kalimat analitis yang panjang dan bertingkat (24 sampai 34 kata, merajut 2-3 fakta padat dengan konjungsi subordinatif seperti *sehingga, sementara, karena, meskipun, guna*, dengan maksimal 1-2 koma yang wajib menurut EYD V).
   * **Kurangi tanda baca koma berlebihan:** hindari penumpukan 3+ koma sisipan dalam kalimat pendek/sedang; pecah kalimat berkoma banyak yang bertele-tele tanpa menghilangkan variasi panjang kalimat (*burstiness*).
   * Target terukur: standar deviasi panjang kalimat (`burstiness_sd`) minimal **5.5 kata** dan *trigram overlap* terhadap input **kurang dari 30%**.
3. **Ragam Jurnal Ilmiah Baku (TBBBI), Diatesis Pasif/Aktif Objektif, Struktur S-P-O-K Padat, & Variasi Kata:**
   * **Diatesis objektif tanpa bentrok (pasif & pertukaran aktif-pasif):** jaga nada ilmiah yang dingin, netral, dan objektif tanpa emosi maupun kata ganti orang pertama subjektif (*saya, kami, kita*). **Saat menulis dari awal:** dominasikan kalimat pasif objektif (~60-70%) dipadukan aktif objektif bersubjek fenomena/objek (~30-40%). **Saat menyunting/memparafrase:** balikkan diatesis aktif menjadi pasif dan pasif menjadi aktif objektif secara bergantian dari kalimat sumber agar pola sintaksis tidak meniru sumber.
   * **Struktur S-P-O-K padat & anti-pemborosan kata:** susun kalimat dengan kerangka Subjek-Predikat-Objek-Keterangan (S-P-O-K) yang jelas, tegas, dan hemat kata per kalimat; hindari pemborosan kata, pleonasme, dan pengisi hampa.
   * **Anti-pengulangan kata dalam satu paragraf:** hindari mengulang kata umum yang sama (verba, nomina umum, adjektiva, atau konjungsi) di dalam satu paragraf yang sama; gunakan sinonim baku KBBI/tesaurus atau ubah susunan kalimat (kecuali istilah teknis kunci, variabel, dan label rujukan yang wajib konsisten).
   * **Hindari penghubung klise & hirarki padanan variasi parafrase:** hindari kata *"namun"*, *"selanjutnya"*, *"oleh karena itu"*, *"dalam hal ini"*, dan *"dengan demikian"*. **Prioritas 1:** buang frasa transisi/pembuka dan langsung masuk ke inti kalimat (atau leburkan dengan konjungsi *sehingga, sementara, meskipun*). **Prioritas 2 (hanya jika alur antarparagraf benar-benar putus tanpa penghubung):** pilih variasi pengganti paling ringkas dari daftar berikut:
     * *Berdasarkan hasil penelitian* -> *Dari temuan penelitian ini*
     * *Menurut pendapat* -> *Sebagaimana dijelaskan oleh*
     * *Oleh karena itu* -> *Atas dasar tersebut* (atau leburkan memakai *sehingga*)
     * *Selain itu* -> *Di samping hal tersebut*
     * *Dengan demikian* -> langsung ke inti simpulan (atau *Atas dasar tersebut*; hindari *maka dari itu* di jurnal formal)
     * *Hal ini menunjukkan bahwa* -> *Temuan tersebut mengindikasikan bahwa*
     * *Dapat disimpulkan bahwa* -> langsung nyatakan simpulan (atau *Kesimpulan yang diperoleh adalah*)
     * *Dalam penelitian ini* -> *Pada studi yang dilakukan*
     * *Memiliki pengaruh terhadap* -> *Berpengaruh pada* / *memengaruhi*
     * *Bertujuan untuk mengetahui* -> *Dilakukan untuk mengidentifikasi*
     * *Hasil penelitian menunjukkan* -> *Temuan studi memperlihatkan*
     * *Berdasarkan uraian di atas* -> *Merujuk pada penjelasan sebelumnya*
     * *Sangat penting untuk* -> langsung nyatakan peran/fungsi konkretnya (atau *Berperan penting dalam*)
   * Pangkas verba ringan hampa (*melakukan analisis terhadap* menjadi *menganalisis*, *memberikan pengaruh terhadap* menjadi *memengaruhi*, *mengalami peningkatan sebesar* menjadi *meningkat sebesar*).
   * Gunakan ragam tulis formal ilmiah tanpa kosakata percakapan (*bikin, nggak, gak, cuma, banget, kayaknya, gimana*) dan tanpa padanan sastra janggal.
   * Pertahankan derajat modalitas asli (hipotesis/harapan tidak boleh berubah menjadi kepastian empiris).
4. **Anti-Halusinasi Istilah & Fakta:**
   * Dilarang keras menyisipkan istilah teknis ke paragraf yang faktanya tidak menyebut istilah tersebut.
   * Dilarang menerjemahkan paksa istilah teknis disiplin ilmu yang sudah lazim digunakan dalam bahasa aslinya pada teks sumber.
   * Dilarang mengarang angka, sitasi, metode, atau batasan studi baru yang tidak ada di sumber.
5. **Penomoran Wajib Berurut & Fitur Numbering Asli Word (`List Number`):**
   * Setiap blok daftar/langkah wajib ditulis pada baris terpisah (dipisahkan `\n`) memakai angka berurut `1. `, `2. `, `3. ` dengan satu spasi setelah titik tanpa nomor lompat atau ganda.
   * Dilarang memakai bullet simbol (`-`, `*`, `•`, `▪`) dan dilarang menempelkan nomor dalam satu baris (`utama:1. ... selesai.2.`).
   * **Saat membuat file Word (`.docx`):** setiap daftar bernomor **wajib menggunakan fitur Numbering bawaan Microsoft Word (`style List Number`)**, bukan mengetik angka manual sebagai teks biasa, dan **setiap blok daftar baru wajib dimulai ulang dari `1., 2., 3.`** secara berurut (memakai instans `numId` + `startOverride` terpisah agar tidak melanjutkan nomor dari daftar sebelumnya).
   * Jika teks sumber tidak berisi daftar, tulis sebagai paragraf prosa normal.
6. **Kepatuhan EYD V Lintas Bidang, Huruf Kapital Singkatan, & Larangan Simbol (Prinsip Universal):**
   * Berlaku umum untuk seluruh istilah asing/Latin non-KBBI di disiplin ilmu apa pun tanpa daftar kosakata tertutup.
   * **Bahasa asing wajib miring (*italic*):** Miringkan secara konsisten dan utuh setiap istilah asing/Latin yang belum diserap KBBI, termasuk frasa multi-kata dan kata majemuk ber-hyphen, tanpa memotong sebagian frasanya. Pisahkan imbuhan atau bentuk terikat Bahasa Indonesia yang melekat pada unsur asing dengan tanda hubung ASCII `-` dan miringkan hanya unsur asingnya.
   * **Singkatan wajib huruf kapital penuh & tegak:** Setiap singkatan yang dibentuk dari huruf awal kata (nama lembaga, organisasi, dokumen resmi, maupun istilah teknis) wajib ditulis dengan **huruf kapital penuh tanpa titik dan tetap tegak** sesuai kaidah EYD V (kecuali satuan baku SI atau notasi resmi yang ditetapkan EYD V). Tulis tegak pula untuk kata serapan yang sudah baku di KBBI serta label `Tabel`/`Gambar`.
   * **Larangan simbol non-baku & pengecualian resmi:** **Dilarang keras** memakai emoji, ikon, panah (`->`, `=>`, panah Unicode), centang/silang, garis dekoratif (`---`, `===`), ampersand (`&`) di luar format sitasi baku (tulis `dan`), tilde (`~`), tanda pisah panjang (em-dash/en-dash), simbol kali Unicode, kutip lengkung, heading `#` pada prosa biasa, bold `**`, bullet simbol, atau bintang bertumpuk. Yang diizinkan hanyalah tanda baca ASCII baku EYD V (`.`, `,`, `;`, `:`, `?`, `!`, `(`, `)`, `"`, `'`, `-`), huruf `x` kecil untuk dimensi/resolusi, tanda `%` rapat tanpa spasi, notasi satuan/persamaan/sitasi resmi dari sumber, sintaks LaTeX (`$...$` / `$$...$$`) khusus rumus di chat/Markdown, penanda miring tunggal (`*...*`) di antarmuka teks polos, serta awalan `# `/`## `/`### ` khusus pemetaan `Heading 1-3` saat ekspor `.docx`.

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

1. **Integritas Data & Sitasi:** Seluruh angka, tanda persen rapat tanpa spasi, dimensi/satuan ukur, jumlah sampel, label tabel/gambar, dan sitasi 100% identik dengan sumber.
2. **Nol Halusinasi:** Tidak ada istilah teknis yang diselipkan ke paragraf yang tidak menyebutnya, dan tidak ada fakta/batasan baru yang dikarang.
3. **Nol Klise & Nol Simbol Non-Baku:** Tidak ada *"Pada/Di era..."*, *"Secara keseluruhan,"*, *"tidak hanya... tetapi juga"*, emoji, ikon, panah, centang/silang, garis dekoratif, ampersand di luar sitasi, em-dash, en-dash, bullet simbol, atau bintang Markdown mentah yang rusak.
4. **Penomoran, Singkatan Kapital, & EYD V:** Daftar memakai `1., 2., 3.` berurut di baris terpisah (pada `.docx` wajib fitur Numbering asli Word `List Number` dan mulai ulang dari `1.` tiap blok daftar baru); istilah asing konsisten miring; imbuhan + kata asing dipisah tanda hubung; singkatan huruf awal ditulis kapital penuh dan tegak.
5. **Format Keluaran Bersih:** Tampilkan langsung teks hasil suntingan yang siap salin ke Word/Google Docs tanpa pengantar basa-basi.
