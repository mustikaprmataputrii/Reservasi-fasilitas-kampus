# Sistem Reservasi Fasilitas Kampus — Odoo 19 ERP

Modul reservasi fasilitas kampus berbasis **Odoo 19 Community** yang dikembangkan sebagai
Capstone Project mata kuliah **Manajemen Proyek**, Program Studi S1 Teknik Informatika.

Modul menolak bentrok jadwal secara otomatis, mencatat jejak audit persetujuan, dan
menyediakan kalender ketersediaan serta laporan rekap pemakaian fasilitas.

---

## Identitas Kelompok 8

| Peran | Nama | NIM |
|---|---|---|
| Ketua / Project Manager & Business Analyst | Sri Mustika Indah Permata Putri | 240605110159 |
| Anggota / Developer & QA | Agni Galuh Essa Vandriya | 240605110183 |

**Kelas / Semester:** Project Manajement H / Semester 5
**Dosen Pengampu:** Dr.Ir.Supriyono.,S.Kom.,M.Kom
**Periode Proyek:** 5 Oktober – 17 November 2026 (32 hari kerja)

---

## Latar Belakang

Pengelolaan reservasi fasilitas kampus (ruang kelas, aula, laboratorium, lapangan) masih
dilakukan secara manual melalui pesan WhatsApp dan buku catatan. Akibatnya muncul
jadwal bentrok, *double booking*, tidak ada jejak audit siapa menyetujui apa, dan rekap
pemakaian fasilitas memakan waktu karena harus dihitung ulang dari catatan terpisah.

Modul ini menggantikan proses tersebut dengan alur
**pengajuan → persetujuan → notifikasi status** yang tercatat otomatis di dalam Odoo.

---

## Fitur Utama

| Kode | Fitur | Keterangan |
|---|---|---|
| AC-01 | Autentikasi & hak akses | 2 grup keamanan, 12 baris ACL, 4 record rule. Mahasiswa hanya melihat reservasi miliknya dan tidak dapat membuka Log Persetujuan. |
| AC-02 | Penolakan bentrok otomatis | Constraint menolak pengajuan pada fasilitas & rentang waktu yang tumpang tindih. |
| AC-03 | Persetujuan & jejak audit | Tombol Setujui/Tolak mengubah status dan menulis baris Log Persetujuan otomatis. |
| AC-04 | Kalender ketersediaan | Tampilan kalender per fasilitas beserta reservasi disetujui. |
| AC-05 | Laporan rekap | Daftar reservasi dapat difilter per fasilitas, tanggal, dan status. |
| AC-06 | UAT | 3 skenario diuji bersama pengguna nyata dan disetujui dengan berita acara. |

### Menu Aplikasi

- **Reservasi Kampus → Kalender & Pengajuan** — papan kanban, daftar, dan kalender reservasi
- **Reservasi Kampus → Data Fasilitas** — master fasilitas & jenis fasilitas
- **Reservasi Kampus → Log Persetujuan** — jejak audit keputusan admin
- **Manajemen Proyek** — Stakeholder, Rencana Komunikasi, Register Risiko, Kasus Pengujian, Log Perubahan & Isu

---

## Struktur Repositori

```
.
├── addons/
│   └── kampus_reservasi/        # addon utama (v1.2)
│       ├── __manifest__.py
│       ├── models/              # reservasi, fasilitas, jenis_fasilitas,
│       │                        # log_persetujuan, stakeholder, manajemen_proyek
│       ├── controllers/         # endpoint website / portal mahasiswa
│       ├── data/                # ir.sequence (RSV/2026/0001)
│       ├── security/            # security.xml + ir.model.access.csv
│       └── views/               # reservasi, fasilitas, manajemen proyek,
│                                # menu, website_templates
├── etc/
│   └── odoo.conf                # konfigurasi (tanpa kredensial)
├── docs/
│   ├── LKM_Capstone_Manajemen_Proyek_Kelompok_8.docx
│   ├── Laporan_Proyek_Akhir_Kelompok_8.docx
│   ├── Manual_Pengguna_Kelompok_8.pdf
│   ├── Dokumentasi_Teknis_Kelompok_8.pdf
│   ├── Data_Pra_Pasca_Kelompok_8.pdf
│   ├── Analisis_EVM_Akhir_Kelompok_8.pdf
│   ├── Laporan_Penutupan_Proyek_Kelompok_8.pdf
│   ├── Ringkasan_EVM_Reservasi_Kampus.pdf
│   ├── Task_A-E_Perencanaan.pdf
│   ├── Methodology_Canvas.pdf
│   ├── Notula_Wawancara_Sarpras.docx
│   ├── Hasil_dan_Pembahasan.docx
│   └── screenshots/             # 26 bukti screenshot & chart
├── docker-compose.yml
├── .env.example
└── .gitignore
```

---

## Cara Menjalankan

### Prasyarat

- [Docker](https://docs.docker.com/get-docker/) + Docker Compose
- Port `10019` (HTTP) dan `20019` (longpolling) tersedia

### Langkah

```bash
# 1. Clone repositori
git clone https://github.com/mustikaprmataputrii/Reservasi-fasilitas-kampus.git
cd Reservasi-fasilitas-kampus

# 2. Siapkan environment
cp .env.example .env
#    lalu edit .env dan isi POSTGRES_PASSWORD

# 3. Nyalakan container
docker compose up -d

# 4. Buka Odoo
#    http://localhost:10019
```

### Instalasi Modul

1. Login sebagai administrator.
2. Aktifkan **Developer Mode** (`Settings → Activate the developer mode`).
3. Masuk **Apps → Update Apps List**.
4. Cari **Sistem Reservasi Fasilitas Kampus**, lalu klik **Install**.

Modul akan otomatis membuat grup keamanan, sequence `RSV/2026/0001`, serta seluruh menu.

> **Catatan:** master password (`admin_passwd`) sengaja tidak disertakan di repositori.
> Set nilainya pada `etc/odoo.conf` secara lokal atau lewat environment variable
> sebelum menjalankan container.

---

## Model Data

| Model | Keterangan |
|---|---|
| `kampus.reservasi` | Pengajuan reservasi: kode, pemohon, fasilitas, tanggal, jam mulai/selesai, peserta, status |
| `kampus.fasilitas` | Master fasilitas: nama, jenis, lokasi, kapasitas |
| `kampus.jenis.fasilitas` | Kategori fasilitas (ruang kelas, laboratorium, aula, lapangan) |
| `kampus.log.persetujuan` | Jejak audit: reservasi, admin, keputusan, alasan, waktu |
| `kampus.stakeholder` | Register stakeholder proyek |
| `kampus.rencana.komunikasi` | Rencana komunikasi proyek |
| `kampus.risiko` | Register risiko (P × I) |
| `kampus.kasus.uji` | Kasus pengujian dan statusnya |
| `kampus.log.perubahan` | Log perubahan & isu proyek |

### Aturan Validasi

- `jam_selesai` harus lebih besar dari `jam_mulai`
- `jumlah_peserta` harus lebih dari 0
- Tidak boleh ada reservasi lain pada **fasilitas** dan **rentang waktu** yang sama
  (kecuali reservasi berstatus *Ditolak*)
- Kode reservasi dibuat otomatis melalui `ir.sequence` (`RSV/2026/0001`, dst.)

---

## Hasil Pengujian

| Test ID | Skenario | Status |
|---|---|---|
| TC-01 | Login sesuai peran (Admin Sarpras vs Mahasiswa) | **Pass** |
| TC-02 | Membuat reservasi baru | **Pass** |
| TC-03 | Approval admin + log persetujuan otomatis | **Pass** |
| TC-04 | Laporan/filter reservasi | **Pass** |
| TC-05 | Input tidak valid (jam terbalik, peserta ≤ 0, bentrok) | **Pass** |

Seluruh pengujian dijalankan pada 11 November 2026. Tiga skenario UAT disetujui pengguna
dengan berita acara.

---

## Manajemen Proyek — Ringkasan EVM

| Metrik | Nilai |
|---|---|
| BAC (Budget at Completion) | Rp 9.372.000 |
| PV (Planned Value) | Rp 8.520.000 |
| EV (Earned Value) | Rp 8.520.000 |
| AC (Actual Cost) | Rp 8.020.000 |
| CPI | 1,06 (under budget) |
| SPI | 1,00 (on schedule) |
| CV | +Rp 500.000 |
| SV | Rp 0 |
| Effort | 172 jam (Sri 44 jam, Agni 128 jam) |

Jalur kritis: **A – B – C – D – G – I – K – L – M – N – P – Q** (32 hari kerja, total float 0).

> **Catatan jujur:** CPI/SPI sempat turun ke 0,75 / 0,56 pada milestone M2. Setelah
> ditelusuri, penyebabnya adalah artefak metode pengukuran 0/100 (pekerjaan berjalan
> bernilai EV = 0), **bukan** keterlambatan nyata. Pengukuran kemudian diubah berbasis
> stage dan angka kembali normal.

---

## Batasan

Beberapa hal berikut berada **di luar** ruang lingkup proyek dan tidak diimplementasikan:

- Pembayaran / biaya sewa fasilitas (butuh *payment gateway*)
- Integrasi otomatis dengan SIAKAD (tidak ada API resmi)
- Aplikasi mobile native (antarmuka web Odoo sudah responsif)
- Analitik prediktif okupansi fasilitas (data historis tidak memadai)
- **Gantt View** di dalam Odoo — hanya tersedia di Odoo **Enterprise**, sedangkan proyek
  ini memakai Odoo 19 **Community**. Gantt chart disusun sebagai artefak terpisah
  dari data jadwal Odoo.

### Known Issues

- Kalender belum menampilkan nama pemohon (umpan balik UAT nomor 2).
- Dua reservasi lama (`IT INCU`, `Study Club`) belum memiliki nomor `ir.sequence`
  dan sengaja dipertahankan sebagai data uji TC-01/TC-02.

---

## Lisensi

Kode addon `kampus_reservasi` dilisensikan under **LGPL-3.0**, mengikuti lisensi Odoo.
Berkas `docker-compose.yml` dan `etc/` diadaptasi dari
[minhng92/odoo-19-docker-compose](https://github.com/minhng92/odoo-19-docker-compose) (MIT).

---

## Bukti dan Artefak

Seluruh artefak manajemen proyek, tangkapan layar implementasi, dan analisis EVM
tersedia di folder [`docs/`](docs/):

- **LKM Capstone** — 17 tabel terisi, 26 gambar bukti
- **Laporan Proyek Akhir** — ruang lingkup, jadwal, biaya, sumber daya, risiko, penutupan
- **Manual Pengguna** — panduan operasional bagi mahasiswa dan admin Sarpras
- **Dokumentasi Teknis** — struktur modul, model, ACL, dan catatan perawatan
- **Analisis EVM Akhir** — kurva-S, CPI/SPI, dan variansi biaya-jadwal
- **Laporan Penutupan** — serah terima dan lessons learned
