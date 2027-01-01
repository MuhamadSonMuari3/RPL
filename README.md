# Aplikasi UTS Rekayasa Perangkat Lunak (Python Flask + Vercel)

Aplikasi web **Ujian Tengah Semester (UTS)** untuk mata kuliah **Rekayasa Perangkat Lunak (RPL)** berbasis **Python (Flask)** yang siap di-deploy ke **Vercel**.

## Fitur Utama
- **Halaman Identitas Peserta**: Input Nama Lengkap, NIM, dan Kelas sebelum memulai ujian.
- **20 Soal Pilihan Ganda RPL**: Mencakup topik Pengantar RPL, SDLC (Waterfall, Spiral), Agile/Scrum, Rekayasa Kebutuhan (SRS), Pemodelan UML (Use Case, Class, Sequence), Desain & Arsitektur (MVC, Coupling/Cohesion), Pengujian (Black-Box, Regression, Verifikasi vs Validasi), VCS (Git), Refactoring, dan Pemeliharaan.
- **Timer Hitung Mundur 60 Menit**: Pengumpulan otomatis saat waktu habis.
- **Navigasi Soal & Penanda Ragu-ragu**: Grid nomor soal interaktif dengan penyimpanan sementara (`localStorage`).
- **Penilaian Otomatis & Pembahasan**: Menampilkan skor (0–100), grade huruf (A–E), status lulus/tidak, serta pembahasan tiap soal.
- **Cetak / Simpan PDF**: Mendukung cetak hasil ujian langsung dari browser.

## Menjalankan Secara Lokal
```bash
pip install -r requirements.txt
python app.py
```
Buka browser ke `http://127.0.0.1:5000`.

## Deploy ke Vercel
### Cara 1: Melalui GitHub (Direkomendasikan)
1. Push seluruh isi folder ini ke repository GitHub Anda.
2. Buka [vercel.com](https://vercel.com), login, lalu klik **Add New Project**.
3. Pilih repository tersebut dan klik **Deploy** (konfigurasi `vercel.json` dan `api/index.py` sudah siap otomatis).
4. (Opsional) Tambahkan Environment Variable `SECRET_KEY` di pengaturan proyek Vercel.

### Cara 2: Melalui Vercel CLI
```bash
npm i -g vercel
vercel --prod
```
