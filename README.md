# 🎓 Final Project RSBP: Sistem Eksplorasi Lab, Topik & Pembimbing TA

> **Knowledge-Based System** untuk membantu mahasiswa Informatika ITS menemukan lab, arah topik, dan calon dosen pembimbing TA yang relevan, **beserta alasannya**.

| | |
|---|---|
| 👥 **Tim** | 🟡 **Embun** · 🟢 **Nayla** |
| 📅 **Deadline FP** | **16 Desember 2026** (target tim: selesai minggu 7–13 Des) |
| 📽️ **Slide proposal** | [KBS for Thesis Lab, Topic & Advisor Exploration — Proposal](https://claude.ai/artifact/XEcroazJtXWWv5axAbk3DW) |
| 📊 **Data** | `RSBP_knowledge_base_data.xlsx` |
| 💻 **Repo kode** | `[isi link GitHub]` (cara menjalankan: [bagian 10](#10--kode--cara-menjalankan)) |

**Kode warna penanggung jawab di seluruh dokumen ini:**
🟡 **Embun** (Ontology & Aplikasi) · 🟢 **Nayla** (Data & Reasoning) · 🔵 **Bareng**

---

## 📌 Daftar Isi
1. [Ketentuan Tugas (resmi)](#1--ketentuan-tugas-resmi)
2. [Ringkasan Proyek](#2--ringkasan-proyek)
3. [Pembagian Peran](#3--pembagian-peran)
4. [Step by Step](#4--step-by-step)
5. [Rencana Pengujian & Evaluasi](#5--rencana-pengujian--evaluasi)
6. [Panduan Membaca Data](#6--panduan-membaca-data)
7. [Tips Kerja Bareng](#7--tips-kerja-bareng)
8. [Pertanyaan untuk Dosen](#8--pertanyaan-untuk-dosen)
9. [Checklist Akhir](#9--checklist-akhir)
10. [Kode & Cara Menjalankan](#10--kode--cara-menjalankan)

---

## 1. 📋 Ketentuan Tugas (resmi)

> Membangun **knowledge-based system yang berfungsi** untuk masalah nyata, memakai **minimal satu teknik representasi pengetahuan** (KR), dari identifikasi masalah sampai implementasi dan **evaluasi**.

Proyek kita memakai **dua** teknik KR: **Ontology** (OWL) dan **Rules** (FOL → SPARQL). ✅

### Komponen wajib laporan → posisinya di proyek kita

| # | Komponen (dari ketentuan) | Isi yang diminta | Di proyek kita | Siapa |
|---|---|---|---|---|
| 1 | **Introduction / Case Study** | Masalah, domain, latar belakang · **kenapa pendekatan knowledge-based cocok** · tujuan & ruang lingkup | Slide proposal 1–3 + alasan di [bagian 2](#2--ringkasan-proyek) | 🟡 |
| 2 | **Dataset / Knowledge Sources** | Sumber pengetahuan · **cara dikumpulkan, diekstrak, dipilih** · **contoh data** & dokumentasi sumber | Spreadsheet + kolom `source_url` + sheet `Notes` | 🟢 |
| 3 | **Method** | KR yang dipakai & **alasan memilihnya** · mekanisme reasoning/inferensi · cara pengetahuan diolah jadi output | Ontology, 4 jenis penalaran, aturan FOL, tingkat kecocokan | 🟡 ontology · 🟢 aturan & inferensi |
| 4 | **Implementation** | Sistem yang berfungsi · **bagaimana KR & reasoning terintegrasi** ke sistem · **contoh input → proses → output** | Aplikasi Streamlit + `queries.py` + reasoner | 🟡 |
| 5 | **Evaluation** | Kasus uji **dan metrik** · kenapa kasus uji mewakili domain · **validasi pakar** (atau metode lain) · hasil, keterbatasan, perbaikan | [Bagian 5](#5--rencana-pengujian--evaluasi). Validasi memakai **metode lain**: uji retrospektif + validasi data | 🟢 |

### Deliverables yang dikumpulkan
- [ ] 📝 **Laporan** berisi kelima komponen di atas
- [ ] 🖥️ **Demo sistem** yang berjalan
- [ ] 🧠 **Model KR**: `schema.owl` + `ontology_full.owl` + diagram ontology + daftar aturan FOL
- [ ] 📊 **Hasil evaluasi + bukti**: tabel hasil uji, perhitungan metrik (% lulus, Hit@5, akurasi data), screenshot

### Yang sudah diputuskan
- [x] ~~Wajib ada prototipe?~~ → **Ya, sistem harus berfungsi.**
- [x] ~~Format laporan?~~ → **Mengikuti 5 komponen di atas.**
- [x] Demo proposal → **selesai, tidak ada revisi konsep.**
- [x] Data mahasiswa → **tidak ada data mahasiswa asli maupun fiktif yang disimpan**. Pengguna aplikasi dijadikan individu `Student` sementara (hanya di memori selama sesi).
- [x] Validasi → **tanpa pakar**. Memakai "metode lain" yang diizinkan ketentuan: **uji retrospektif** (pembimbing asli TA terdahulu, Hit@5) + **validasi data** (cek pemetaan ke sumber asli).
- [x] Deadline → **16 Desember 2026**.
- [ ] Tanggal pasti deadline & format presentasi akhir?

---

## 2. 💡 Ringkasan Proyek

### Masalah
Mahasiswa memulai TA dari kondisi berbeda: ada yang **sudah punya topik**, ada yang **baru punya minat**, ada yang **sudah memilih lab**. Informasi lab, dosen, dan topik tersebar di banyak halaman.

### Solusi
Sistem berbasis **ontology + aturan** yang:
1. Merekomendasikan **lab** dan **dosen** yang relevan.
2. Menjelaskan **alasannya** (jalur hubungan di knowledge base).
3. Menandai informasi yang **belum diketahui**, bukan menebaknya.

> ⚠️ Sistem hanya **memberi rekomendasi**. Keputusan dan penetapan pembimbing tetap lewat proses resmi.

### Kenapa pendekatan knowledge-based? *(wajib dijelaskan di laporan, komponen 1 & 3)*
| Kebutuhan | Kenapa KBS/ontology, bukan database biasa atau ML |
|---|---|
| Rekomendasi harus **bisa dijelaskan** | Setiap hasil punya jalur relasi yang bisa ditelusuri (lab ← fokus ← bidang ← minat). Model ML sulit menjelaskan ini |
| Pengetahuan bersifat **hierarkis** | Bidang punya induk–anak; reasoner menyimpulkan hubungan tidak langsung secara otomatis (transitif) |
| Fakta bisa **disimpulkan**, bukan diinput semua | Keahlian dosen disimpulkan dari publikasi (property chain) |
| Data **tidak lengkap** | Open World Assumption: yang tidak tercatat dianggap *unknown*, bukan "tidak" |
| **Tidak ada data latih** (riwayat pilihan mahasiswa) | ML butuh banyak contoh berlabel; KBS cukup dengan pengetahuan domain yang dikumpulkan |

### 🖥️ Produk akhir
**Aplikasi web sederhana** tempat mahasiswa memilih minat/topik/lab, lalu melihat rekomendasi lab & dosen lengkap dengan alasan dan tingkat kecocokan.

```
schema_v2.owl  ◀── class & property dirancang di Protégé   🟡 Embun
        +
RSBP_knowledge_base_data.xlsx
        │  skrip impor import_data.py (owlready2)          🟡 Embun
        ▼
   ontology_full.owl  (schema + data)
        │  aturan FOL → queries.py (Python/SPARQL)          🟢 Nayla
        ▼
   Aplikasi Streamlit app.py + reasoner HermiT          🟡 Embun
        │
        ▼
   Mahasiswa: pilih minat → lihat lab, dosen, alasan
```

### Isi ontology

```
Student        ──hasInterest───▶  ResearchField
Student        ──proposes──────▶  ThesisTopic
ThesisTopic    ──relatedTo─────▶  ResearchField
Lab            ──focusesOn─────▶  ResearchField
Lab            ──hasProcess────▶  AdvisingProcess
Lecturer       ──memberOf──────▶  Lab
Lecturer       ──hasExpertise──▶  ResearchField
Publication    ──writtenBy─────▶  Lecturer
Publication    ──discusses─────▶  ResearchField
ResearchField  ──subFieldOf────▶  ResearchField   (transitif)
```
Diagram versinya ada di **slide 4** proposal.

| Class | Isi | Sumber data |
|---|---|---|
| `Lab` | 8 lab Informatika ITS | sheet `Lab` |
| `Lecturer` | 24 dosen terpilih (3 per lab) | sheet `Lecturer` (kolom `use_in_ontology = yes`) |
| `ResearchField` | 67 bidang, bertingkat | sheet `ResearchField` |
| `Publication` | judul publikasi dosen | sheet `ExampleTopic` (tipe *lecturer publication*) |
| `ThesisTopic` / contoh topik | TA terdahulu, penelitian lab | sheet `ExampleTopic` |
| `AdvisingProcess` | proses umum pemilihan pembimbing | sheet `AdvisingProcess` |
| `Student` | Pengguna aplikasi, dibuat saat tombol diklik (`hasInterest` / `proposes` dari isian form), tidak disimpan ke file | aplikasi |

### 4 jenis penalaran (inti nilai RSBP proyek ini)

| # | Penalaran | Contoh | Materi RSBP |
|---|---|---|---|
| 1 | **Hierarki bidang** (transitif) | Minat *Knowledge Graph* → cocok dengan lab berfokus *Knowledge Engineering* | Semantic Network, Protégé |
| 2 | **Keahlian dari publikasi** | Dosen menulis paper tentang KG → disimpulkan *hasExperienceIn* KG | Ontology, property chain |
| 3 | **Tingkat kecocokan** | Kuat / Sedang / Lemah + alasan | FOL, Description Logic, SPARQL |
| 4 | **Unknown ≠ tidak** | Syarat khusus lab tidak ada datanya → *unknown*, bukan "tidak ada" | Open World Assumption, Z3 |

**Definisi tingkat kecocokan:**

| Tingkat | Syarat |
|---|---|
| 🟢 **Kuat** | Bidang cocok **langsung**, dan bukti keahlian dari data **terbaru** (portal 2025–2026) atau tercatat resmi |
| 🟡 **Sedang** | Cocok **lewat bidang induk atau sub-bidang**, atau bukti hanya dari data **lama** (handbook ~2021) |
| ⚪ **Lemah** | Hanya **fokus lab** yang cocok, belum ada bukti dari dosennya |

Di aplikasi dan kode, ketiga tingkat ini ditulis **Strong / Medium / Weak**.

---

## 3. 👥 Pembagian Peran

| | 🟡 **Embun — Ontology & Aplikasi** | 🟢 **Nayla — Data & Reasoning** |
|---|---|---|
| **Fokus** | Struktur pengetahuan dan tampilan produk | Isi pengetahuan dan cara sistem menyimpulkan |
| **Tools utama** | Protégé, Python (owlready2) + Streamlit | Spreadsheet, FOL, SPARQL, Python |
| **Hasil akhir** | `schema_v2.owl` + **skrip impor** + **aplikasi web** | Aturan FOL & query (`queries.py`), validasi data, evaluasi |
| **Bagian laporan** | Bab 1 Introduction, Bab 3 (ontology), Bab 4 Implementation | Bab 2 Knowledge Sources, Bab 3 (aturan & inferensi), Bab 5 Evaluation |

> Skrip impor awalnya tugas 🟢 Nayla, lalu dikerjakan 🟡 Embun karena langsung bergantung pada schema. Nayla tetap membacanya untuk bahan Bab 2.

**Titik serah terima:**
1. ✅ 🟡 Embun → 🟢 Nayla : `schema_v2.owl`, `import_data.py`, `ontology_full.owl` (semua data), `queries.py` versi awal, `app.py`.
2. 🟢 Nayla → 🟡 Embun : `queries.py` versi akhir (boleh diganti SPARQL, tapi nama fungsi & bentuk hasil tetap, lihat [bagian 10](#10--kode--cara-menjalankan)).
3. 🟢 Nayla → 🟡 Embun : pemetaan bidang per judul publikasi yang sudah diperbaiki (lihat masalah data di bagian 10), lalu Embun menjalankan ulang skrip impor.

---

## 4. 🪜 Step by Step

### ✅ Step 0 — Persiapan proposal *(sudah selesai)*
| Tugas | Siapa | Status |
|---|---|---|
| Menyusun konsep dan slide proposal | 🔵 | ✅ |
| Mengumpulkan data (lab, dosen, bidang, publikasi, contoh topik) | 🔵 | ✅ |

---

### ✅ Step 1 — Demo proposal ke dosen *(sudah selesai)*
**Tujuan:** dapat persetujuan dan arahan.

| # | Tugas | Siapa | Detail |
|---|---|---|---|
| 1.1 | Isi nama, NRP, tanggal di slide cover | 🔵 | Slide 1 |
| 1.2 | Bagi slide untuk dipresentasikan | 🔵 | Saran: 🟡 Embun slide 1–4 (ide & ontology), 🟢 Nayla slide 5–7 (contoh penalaran & RSBP) |
| 1.3 | Latihan sekali, ±7–10 menit | 🔵 | Pakai catatan pembicara di tiap slide |
| 1.4 | Ajukan pertanyaan di [bagian 8](#8--pertanyaan-untuk-dosen) | 🔵 | Catat jawabannya di [bagian 1](#1--ketentuan-tugas-resmi) |
| 1.5 | Revisi konsep sesuai masukan | 🔵 | |

---

### 🧱 Step 2 — Membangun ontology di Protégé
**Tujuan:** `schema_v2.owl` (class & property), lalu `ontology_full.owl` (schema + semua data) dari skrip impor. Keduanya dikerjakan Embun.

| # | Tugas | Siapa | Detail |
|---|---|---|---|
| 2.1 | **Sepakati nama** class & property ✅ | 🔵 | Pakai nama di [bagian 2](#2--ringkasan-proyek). Jangan ganti nama di tengah jalan, karena query Nayla bergantung pada nama ini |
| 2.2 | Buat **class** ✅ | 🟡 | `Student`, `ThesisTopic`, `ResearchField`, `Lab`, `Lecturer`, `Publication`, `AdvisingProcess` |
| 2.3 | Buat **object property** + karakteristiknya ✅ | 🟡 | Lihat tabel di bawah ⬇️ |
| 2.4 | Buat **data property** ✅ | 🟡 | `hasName` (**bukan** `name`, karena bentrok dengan `owlready2`), `title`, `year`, `sourceUrl`, `evidenceSource` (*recorded* / *portal 2025-26* / *handbook 2021*), `abbreviation`, `description`, `sourceType` → disimpan sebagai **`schema_v2.owl`** (v2: `sourceUrl` jadi `string`) |
| 2.5 | Isi **individu** lewat **skrip impor Python** ✅ | 🟡 | `import_data.py` membaca spreadsheet → 67 bidang, 8 lab, 24 dosen, 161 publikasi, 14 contoh topik → `ontology_full.owl`. Kalau data berubah, cukup jalankan ulang |
| 2.6 | Individu **Student** ✅ | 🟡 | Tidak ada mahasiswa demo. Aplikasi membuat individu `Student` dari input pengguna saat dipakai |
| 2.7 | Jalankan **reasoner** (HermiT) di `ontology_full.owl` ✅ | 🔵 | Konsisten; transitive, inverse, dan property chain sudah diuji di Protégé |

**Object property yang dibutuhkan:**

| Property | Domain → Range | Karakteristik | Untuk penalaran |
|---|---|---|---|
| `subFieldOf` | ResearchField → ResearchField | **Transitive** | #1 hierarki |
| `focusesOn` | Lab → ResearchField | | |
| `memberOf` | Lecturer → Lab | | |
| `hasExpertise` | Lecturer → ResearchField | (keahlian tercatat) | #3 |
| `writtenBy` / `authorOf` | Publication ↔ Lecturer | **Inverse** satu sama lain | #2 |
| `discusses` | Publication → ResearchField | | #2 |
| `hasExperienceIn` | Lecturer → ResearchField | **Property chain:** `authorOf o discusses` | #2 keahlian disimpulkan |
| `relatedTo` | ThesisTopic → ResearchField | | |
| `hasInterest` | Student → ResearchField | | |
| `proposes` | Student → ThesisTopic | | |
| `hasProcess` | Lab → AdvisingProcess | | #4 |

> 💡 **Property chain di Protégé:** buka `hasExperienceIn` → *SubProperty Of (Chain)* → tulis `authorOf o discusses`.

---

### 🧠 Step 3 — Aturan & query
**Tujuan:** sistem bisa menjawab skenario A, B, C beserta alasannya.

| # | Tugas | Siapa | Detail |
|---|---|---|---|
| 3.1 | Tulis **aturan dalam FOL** | 🟢 | Minimal 5 aturan, lihat contoh di bawah ⬇️ |
| 3.2 | Terjemahkan aturan ke **SPARQL** (atau SWRL) | 🟢 | Satu query per aturan atau per skenario |
| 3.3 | Query **skenario A**: sudah punya topik | 🟢 | Input topik → bidang → lab & dosen + alasan |
| 3.4 | Query **skenario B**: baru punya minat | 🟢 | Input minat → lab + contoh topik |
| 3.5 | Query **skenario C**: sudah pilih lab | 🟢 | Input lab → bidang, dosen, contoh topik, proses |
| 3.6 | Query **tingkat kecocokan** (Kuat/Sedang/Lemah) | 🟢 | Pakai definisi di [bagian 2](#2--ringkasan-proyek) |
| 3.7 | Kumpulkan query di satu file (`queries.py`) dan **serahkan ke Embun** | 🟢 | Supaya bisa langsung dipanggil dari aplikasi |

**Contoh aturan FOL:**
```
R1  ∀x∀y∀z  subFieldOf(x,y) ∧ subFieldOf(y,z) → subFieldOf(x,z)
R2  ∀s∀f∀l  hasInterest(s,f) ∧ focusesOn(l,f) → CandidateLab(s,l)
R3  ∀s∀f∀g∀l hasInterest(s,f) ∧ subFieldOf(f,g) ∧ focusesOn(l,g) → IndirectCandidateLab(s,l)
R4  ∀p∀d∀f  writtenBy(p,d) ∧ discusses(p,f) → hasExperienceIn(d,f)
R5  ∀s∀d∀f  hasInterest(s,f) ∧ hasExperienceIn(d,f) → CandidateLecturer(s,d)
```

**Contoh kerangka SPARQL (skenario A):**
```sparql
PREFIX : <http://example.org/rsbp#>
SELECT ?lecturer ?lab ?field WHERE {
  :Embun :hasInterest ?interest .
  ?interest :subFieldOf* ?field .          # cocok langsung atau lewat bidang induk
  ?lecturer :hasExperienceIn ?interest ;
            :memberOf ?lab .
  OPTIONAL { ?lab :focusesOn ?field . }
}
```

---

### 🖥️ Step 4 — Membangun produk (aplikasi web) ⭐ *wajib*
**Tujuan:** aplikasi yang bisa dicoba dosen, bukan hanya query di Protégé.

| # | Tugas | Siapa | Detail |
|---|---|---|---|
| 4.1 | Siapkan proyek Python ✅ | 🔵 | Install `owlready2`, `streamlit`. **Butuh Java** supaya reasoner HermiT jalan dari Python. Simpan semua di satu repo |
| 4.2 | Muat `ontology_full.owl` + jalankan reasoner di aplikasi ✅ | 🟡 | `owlready2` membuka ontology, lalu `sync_reasoner()` supaya hierarki & `hasExperienceIn` hasil inferensi ikut terbaca |
| 4.3 | Halaman **input** ✅ | 🟡 | Pilih skenario (punya topik / punya minat / sudah pilih lab), lalu pilih bidang atau lab dari dropdown |
| 4.4 | Halaman **hasil** ✅ | 🟡 | Daftar lab & dosen + **tingkat kecocokan** + **alasan** (jalur relasinya) + info yang masih *unknown* |
| 4.5 | Tampilkan **contoh topik** & **proses pembimbingan** ✅ | 🟡 | Untuk skenario B & C |
| 4.6 | Input pengguna jadi individu `Student` ✅ | 🟡 | Tab A: `proposes` + `ThesisTopic`; tab B: `hasInterest` |
| 4.7 | Uji coba bareng & rapikan tampilan | 🔵 | Coba semua skenario sebelum presentasi |
| 4.8 | *(Opsional)* Online-kan aplikasi | 🟡 | Mis. Streamlit Community Cloud, supaya dosen bisa buka lewat link |
| 4.9 | *(Opsional)* Cek syarat ambil TA dengan **Z3** | 🟢 | Materi Propositional Logic |
| 4.10 | *(Opsional)* Kemiripan minat dengan **Neo4j + Jaccard** | 🟢 | Materi Neo4j |

---

### 🧪 Step 5 — Evaluasi & validasi ⭐ *wajib ada metrik*
| # | Tugas | Siapa | Detail |
|---|---|---|---|
| 5.1 | **Uji fungsional** T1–T8 | 🟢 | Jalankan di aplikasi, catat hasil + screenshot. Metrik: **% kasus lulus** |
| 5.2 | Siapkan **data uji retrospektif** | 🟢 | Kumpulkan 10–15 TA terdahulu dari repository ITS yang **pembimbingnya termasuk 24 dosen terpilih**. ⚠️ Jangan masukkan TA ini ke knowledge base, supaya ujinya adil |
| 5.3 | **Uji retrospektif** | 🟢 | Masukkan bidang tiap TA ke sistem → apakah **pembimbing aslinya** muncul di 5 rekomendasi teratas? Metrik: **Hit@5**. Ini pengganti validasi pakar |
| 5.5 | Validasi data | 🟢 | Cek acak 10 pemetaan "kolom hijau" → **% pemetaan benar** |
| 5.6 | *(Opsional)* Uji pengguna | 🔵 | 3–5 mahasiswa mencoba aplikasi + kuesioner singkat (mis. SUS) |
| 5.7 | Analisis hasil, keterbatasan, perbaikan | 🔵 | Bahan bab Evaluasi |
| 5.8 | Perbaiki ontology/query yang salah | 🔵 | |

---

### 📝 Step 6 — Laporan & presentasi akhir
Struktur laporan **wajib** mengikuti 5 komponen ketentuan:

| Bab | Sub-bagian | Siapa | Bahan |
|---|---|---|---|
| **1. Introduction** | Masalah, domain & latar belakang · kenapa knowledge-based · tujuan & ruang lingkup | 🟡 | Slide 1–3, [bagian 2](#2--ringkasan-proyek) |
| **2. Knowledge Sources** | Sumber · cara pengumpulan & seleksi (mis. pemilihan 24 dosen) · contoh data · keterbatasan data | 🟢 | Spreadsheet, sheet `Notes` |
| **3. Method** | Desain ontology & alasan memilih ontology | 🟡 | Diagram, tabel property, screenshot Protégé |
| | Aturan FOL, mekanisme inferensi, tingkat kecocokan | 🟢 | Step 3 |
| **4. Implementation** | Arsitektur sistem · integrasi ontology + reasoner + aplikasi · contoh **input → proses → output** untuk skenario A, B, C | 🟡 | Screenshot aplikasi, `queries.py` |
| **5. Evaluation** | Kasus uji & cakupannya · metrik & hasil · metode validasi (retrospektif + data) · keterbatasan & perbaikan | 🟢 (🔵 diskusi) | Step 5 |
| **Lampiran** | File `.owl`, daftar aturan, contoh data, tabel uji retrospektif | 🔵 | |
| **Slide presentasi akhir** | Ikuti 5 bab di atas + demo langsung | 🔵 | |

---

## 5. 🧪 Rencana Pengujian & Evaluasi

### A. Uji fungsional (setiap kasus mewakili satu skenario atau satu jenis penalaran)

| # | Kasus uji | Mewakili | Hasil yang diharapkan | ✔️ |
|---|---|---|---|---|
| T1 | Minat cocok **langsung** dengan fokus lab | Skenario B · aturan R2 | Lab muncul + alasan | ☐ |
| T2 | Minat hanya cocok dengan **bidang induk** | Penalaran #1 (transitif) | Lab muncul sebagai kecocokan tidak langsung + jalur hierarkinya | ☐ |
| T3 | Dosen ada di lab, tapi **tidak ada bukti keahlian** | Pemisahan `memberOf` vs keahlian | Dosen **tidak** direkomendasikan hanya karena satu lab | ☐ |
| T4 | Dosen punya publikasi di bidang itu, tapi **beda lab** | Penalaran #2 (property chain) | Dosen tetap muncul (lintas lab) | ☐ |
| T5 | Mahasiswa **belum punya topik** | Skenario B | Sistem tetap memberi lab + contoh topik dari minat | ☐ |
| T6 | Info khusus lab **tidak ada** | Penalaran #4 (open world) · Skenario C | Tampil *unknown*, bukan "tidak ada" | ☐ |
| T7 | **Tidak ada** kecocokan di data | Kasus batas | Sistem bilang belum ditemukan kandidat. Uji dengan minat **Quantum Computing** (bidang uji tanpa lab, dosen, induk, maupun sub-bidang) | ☐ |
| T8 | Mahasiswa **sudah punya topik** (judul + bidang) | Skenario A | Lab & dosen + tingkat kecocokan + alasan | ☐ |

### B. Metrik evaluasi

| Metrik | Cara hitung | Mengukur | Target awal |
|---|---|---|---|
| **% kasus lulus** | Kasus lulus ÷ total kasus (T1–T8) | Sistem berjalan sesuai rancangan | 100% |
| **Hit@5** | TA terdahulu yang pembimbing aslinya muncul di 5 rekomendasi teratas ÷ total TA uji | Rekomendasi sesuai kenyataan | ≥ 60% |
| **Akurasi pemetaan data** | Pemetaan "kolom hijau" yang benar ÷ yang dicek | Kualitas knowledge base | ≥ 80% |

> 💡 Target hanya patokan awal. Yang penting di laporan: **hasilnya dijelaskan**, termasuk kenapa ada yang meleset (mis. data publikasi lama, dosen baru tanpa data).

### C. Metode validasi (pengganti validasi pakar)
Ketentuan mengizinkan "validasi pakar **atau metode lain**". Kita memakai:
- **Uji retrospektif:** pembimbing asli dari TA terdahulu dipakai sebagai "jawaban dari kenyataan" (Hit@5).
- **Validasi data:** pemetaan "kolom hijau" dicek ke sumber aslinya (akurasi pemetaan).

Kalimat untuk laporan: *Instead of expert validation, the system was validated against real advisor assignments from past theses (retrospective test) and by checking data mappings against their sources.*

---

## 6. 📊 Panduan Membaca Data

File: **`RSBP_knowledge_base_data.xlsx`**

| Sheet | Isi | Dipakai di |
|---|---|---|
| `README` | Penjelasan sheet & kode warna | — |
| `Lab` | 8 lab, kepala lab, fokus | Step 2.5 |
| `Lecturer` | 51 dosen. Pakai yang `use_in_ontology = yes` (24 dosen) | Step 2.5 |
| `ResearchField` | 67 bidang + `subFieldOf` | Step 2.5 |
| `Lab_focusesOn` | Relasi lab → bidang | Step 2.5 |
| `AdvisingProcess` | Proses umum pembimbingan | Step 2.5 |
| `Lecturer_evidence` | Publikasi & mata kuliah dari handbook (~2021) | Tingkat "Sedang" |
| `Lecturer_research_2026` | Fingerprint & publikasi terbaru dari portal Scholar ITS | Tingkat "Kuat" |
| `ExampleTopic` | 85 contoh topik + sumbernya | Skenario B & C |
| `Notes` | Masalah data & tips demo | Laporan bagian keterbatasan |

**Kode warna di spreadsheet:**
- 🟩 **Hijau** = usulan tim (bukan dari sumber). Perlu dicek.
- 🟨 **Kuning** = belum diketahui. **Biarkan unknown**, jangan diisi tebakan.

**Contoh demo yang bagus dari data asli:**
- **Nurul Fajrin Ariyani (MCI):** fingerprint teratas *Ontology* dan *SWRL*. Cocok untuk mahasiswa minat ontology/KG.
- **Bilqis Amaliah (PKT):** lab-nya tidak fokus ke KG, tapi punya publikasi tentang *Knowledge Graph*. Contoh **lintas lab** (kasus uji T4).
- **Related work** untuk laporan: *Findme-scholar*, sistem rekomendasi peneliti dari dosen Informatika ITS. Jelaskan bedanya dengan sistem kita (ontology + aturan + penjelasan).

---

## 7. 🤝 Tips Kerja Bareng

- 📁 **Satu tempat penyimpanan** (GitHub atau Google Drive). Semua file terbaru di sana.
- 🔒 **Jangan edit file yang sama bersamaan.** `schema.owl` hanya diedit 🟡 Embun. `ontology_full.owl` tidak diedit manual: selalu dibuat ulang oleh `import_data.py` dari `schema_v2.owl` + spreadsheet.
- 🏷️ **Beri versi** pada file: `schema_v1.owl`, `schema_v2.owl`, …
- 🗣️ **Kabari kalau mengganti nama** class/property. Skrip impor, `queries.py`, dan aplikasi akan rusak kalau nama berubah diam-diam.
- 📌 **Mulai kecil:** 1–2 lab dulu sampai query jalan, baru tambah sampai 8 lab.

---

## 8. ❓ Pertanyaan untuk Dosen

Demo proposal sudah selesai tanpa revisi. Keputusan yang diambil dicatat di [bagian 1](#1--ketentuan-tugas-resmi). Yang masih perlu dipastikan:
1. Format presentasi akhir.

---

## 9. ✅ Checklist Akhir

**Proposal**
- [ ] 🔵 Slide terisi nama & NRP
- [x] 🔵 Demo proposal selesai
- [ ] 🔵 Jawaban/masukan dosen dicatat di bagian 1

**Ontology**
- [x] 🟡 Class & object property lengkap (termasuk transitive, inverse, property chain)
- [x] 🟡 Individu 8 lab, 24 dosen, bidang, publikasi, contoh topik
- [x] 🔵 Reasoner jalan, ontology konsisten

**Penalaran**
- [ ] 🟢 ≥ 5 aturan FOL
- [ ] 🟢 Query skenario A, B, C
- [ ] 🟢 Query tingkat kecocokan

**Produk**
- [x] 🟡 Skrip impor data jalan
- [x] 🟡 Aplikasi web jalan (input → hasil + alasan + tingkat kecocokan)

**Evaluasi**
- [ ] 🟢 Uji fungsional T1–T8 + % lulus
- [ ] 🟢 Data uji retrospektif (10–15 TA) + Hit@5
- [ ] 🟢 Akurasi pemetaan data

**Laporan & presentasi**
- [ ] 🟡 Bab 1 Introduction, Bab 3 (ontology), Bab 4 Implementation
- [ ] 🟢 Bab 2 Knowledge Sources, Bab 3 (aturan & inferensi), Bab 5 Evaluation
- [ ] 🔵 Lampiran: `.owl`, aturan FOL, contoh data, tabel uji retrospektif
- [ ] 🔵 Slide presentasi akhir + demo

---

## 10. 💻 Kode & Cara Menjalankan

### File di repo
| File | Isi |
|---|---|
| `schema_v2.owl` | Schema ontology (class & property saja). Diedit di Protégé oleh 🟡 Embun |
| `RSBP_knowledge_base_data.xlsx` | Data sumber |
| `import_data.py` | Membuat `ontology_full.owl` dari schema + spreadsheet |
| `ontology_full.owl` | Schema + semua individu. Hasil skrip, **jangan diedit manual** |
| `queries.py` | Logika rekomendasi (aturan) |
| `app.py` | Aplikasi Streamlit |
| `requirements.txt` | Daftar library Python |
| `.streamlit/config.toml` | Tema warna aplikasi |

### Cara menjalankan
Butuh Python 3.10+ dan Java (untuk reasoner HermiT).
```bash
pip install -r requirements.txt
python import_data.py              # jalankan ulang setiap schema atau spreadsheet berubah
python -m streamlit run app.py
```
Status reasoner tampil di sidebar aplikasi:
- `HermiT reasoner ran successfully.` → aman
- `Reasoner did not run (...)` → Java belum terbaca; aplikasi tetap jalan karena hierarki juga dihitung di `queries.py`
- `Warning: the ontology is INCONSISTENT` → ada data yang bentrok dengan schema; buka `ontology_full.owl` di Protégé dan jalankan reasoner untuk mencari penyebabnya

### Catatan penamaan (penting)
- Property nama tampilan adalah **`hasName`**, bukan `name`, karena `.name` di owlready2 sudah dipakai untuk nama IRI.
- **`sourceUrl`** bertipe `xsd:string`. Di schema v1 tipenya `xsd:anyURI`, dan itu membuat ontology inconsistent karena owlready2 menyimpan teks Python sebagai `xsd:string`.
- **`evidenceSource`** harus persis salah satu dari `recorded`, `portal 2025-26`, `handbook 2021`.
- **`hasExperienceIn`** tidak pernah diisi manual; reasoner menyimpulkannya dari `authorOf o discusses`.
- Ketujuh class saling disjoint, jadi reasoner bisa menangkap salah impor (mis. satu individu jadi Lab sekaligus Lecturer).

### Dari mana `import_data.py` mengambil data
| Elemen ontology | Sumber |
|---|---|
| `ResearchField` + `subFieldOf` | sheet `ResearchField` (+ bidang uji `QuantumComputing` dari `EXTRA_FIELDS`) |
| `Lab` | sheet `Lab` |
| `Lecturer` + `memberOf`, `hasExpertise` | sheet `Lecturer`, hanya `use_in_ontology = yes` (24 dosen) |
| `Lab.focusesOn` | sheet `Lab_focusesOn` |
| `AdvisingProcess` | sheet `AdvisingProcess` (`Process_General`, dihubungkan ke semua lab) |
| `Publication` bukti `handbook 2021` | sheet `Lecturer_evidence`, baris *publication topic* (mata kuliah tidak dipakai) |
| `Publication` bukti `portal 2025-26` | sheet `ExampleTopic`, baris *lecturer publication* |
| `ThesisTopic` | sheet `ExampleTopic`, baris lainnya |
| `Student` | tidak diimpor; dibuat aplikasi dari input pengguna |

`field_id` yang tidak dikenal dan publikasi tanpa dosen terpilih dilewati dan dicetak sebagai *WARNING*.

### Kontrak `queries.py`
Nama fungsi, parameter, dan bentuk hasil **jangan diubah** tanpa kabar. Isinya boleh ditulis ulang (mis. pakai SPARQL).

| Fungsi | Input | Output |
|---|---|---|
| `recommend(onto, fields)` | list individu `ResearchField` | `{"labs": [{lab, level, reasons, path}], "lecturers": [{lecturer, lab, level, reasons, path}]}`. `path` = daftar bidang dari minat ke bidang yang cocok, dipakai untuk diagram |
| `example_topics(onto, fields)` | list bidang | `ThesisTopic` yang terkait bidang itu atau sub-bidangnya |
| `lab_profile(onto, lab)` | satu `Lab` | `{fields, lecturers, topics, processes, unknown}` |

Aturan yang sudah diterapkan:
- Dosen hanya direkomendasikan kalau ada bukti keahlian; sekadar anggota lab tidak cukup (T3).
- Dosen dari lab lain tetap muncul kalau punya bukti (T4).
- Pencarian naik ke bidang induk **dan** turun ke sub-bidang, jadi ke-67 bidang dari spreadsheet selalu punya minimal satu lab atau dosen.
- `EXTRA_FIELDS` di `import_data.py` menambah satu bidang uji, **Quantum Computing**, tanpa data apa pun, khusus untuk T7.
- Data yang tidak ada ditampilkan *unknown* (T6). Semua lab baru punya proses umum, jadi syarat khusus lab tampil *unknown*.
- Hasil diurutkan menurut tingkat, lalu jumlah alasan pendukung.
- Pengguna aplikasi menjadi individu `Student` (sementara, tidak disimpan): tab A membuat `ThesisTopic` + `proposes`, tab B mengisi `hasInterest`, lalu rekomendasi dibaca dari relasi itu. Topik milik `Student` tidak ikut tampil sebagai contoh topik.
- Aplikasi memakai 3 tab (A, B, C), ringkasan angka, kartu hasil dengan badge tingkat, dan diagram jalur penalaran (Graphviz) untuk 3 lab dan 5 dosen teratas.
- Pilihan di widget Streamlit berupa ID teks, karena Streamlit menyalin pilihan dan objek ontology tidak bisa disalin (penyebab `RecursionError`).

### Masalah data yang sudah diketahui
- Di sheet `ExampleTopic`, 71 publikasi dosen memakai daftar bidang yang **sama** untuk semua judul milik satu dosen (mis. *"Cost Supply Method for the Transportation Problem"* tercatat membahas KnowledgeGraph). Rekomendasi per dosen tetap benar, tapi judul yang ditampilkan sebagai alasan bisa tidak nyambung. **Perbaikan:** petakan bidang per judul (🟢 Nayla, Step 5.5).
- Contoh topik baru 14 (TA terdahulu, penelitian lab, HKI), jadi banyak bidang belum punya contoh.
- Dari 24 dosen terpilih, belum ada yang punya keahlian tercatat resmi (`hasExpertise`); hanya halaman Lab PKT yang mencantumkannya, untuk dosen yang tidak terpilih.

---

<sub>Data dikumpulkan 24 Nov 2026 dari web Departemen Informatika ITS, Staff Handbook Informatika, portal Scholar ITS, dan Repository ITS. Detail sumber ada di kolom `source_url` tiap sheet.</sub>