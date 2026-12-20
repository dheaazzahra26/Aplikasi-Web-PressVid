PRESSVID - PETUNJUK MENJALANKAN PROYEK
=====================================

A. ISI FOLDER
-------------
PressVid_Full/
|-- app.py                         Website dan pengatur alur proses video
|-- pressvid_compressor.py         Library algoritma kompresi buatan tim
|-- requirements.txt               Daftar library Python yang diperlukan
|-- PENJELASAN_ALGORITMA.txt       Penjelasan algoritma dengan bahasa sederhana
|-- templates/                     Tampilan halaman website
|-- static/                        CSS dan JavaScript website
|-- uploads/                       Tempat file video sementara
`-- outputs/                       Tempat file hasil MP4

B. PEMBAGIAN BAGIAN PROGRAM
---------------------------
1. app.py
   Mengurus website, menerima unggahan, membaca frame video, mengirim frame ke
   algoritma PressVid, lalu menjalankan FFmpeg untuk menghasilkan MP4.

2. pressvid_compressor.py
   Ini adalah library algoritma buatan tim PressVid. Fungsi compress_frame()
   menjalankan kuantisasi warna pada frame. Rumus kompresi/kuantisasinya ditulis
   sendiri, sedangkan NumPy hanya membantu operasi angka dan array.

3. Flask, Werkzeug, OpenCV, NumPy, dan FFmpeg
   Boleh digunakan untuk bagian pendukung. Tidak perlu membuat website,
   pembaca video, array angka, encoder H.264, atau muxer MP4 dari nol.

C. YANG DIBUTUHKAN
------------------
- Python 3.10 atau lebih baru.
- FFmpeg yang sudah terpasang dan bisa dipanggil dari terminal (PATH Windows).
- VS Code atau editor Python lainnya.

D. CARA MENJALANKAN DI WINDOWS
------------------------------
1. Ekstrak ZIP proyek.
2. Buka folder PressVid_Full di VS Code.
3. Pilih menu Terminal > New Terminal.
4. Buat virtual environment:

       py -m venv .venv

5. Aktifkan virtual environment:

       .venv\Scripts\activate

6. Pasang kebutuhan Python:

       py -m pip install -r requirements.txt

7. Pastikan FFmpeg terdeteksi:

       ffmpeg -version

8. Jalankan website:

       py app.py

9. Buka browser dan kunjungi:

       http://127.0.0.1:5000

10. Unggah video MP4, pilih preset, lalu mulai kompresi.

E. CARA MENGUJI ALGORITMA SAJA
------------------------------
Pastikan requirements sudah dipasang, lalu jalankan:

       py -m unittest -v test_pressvid_compressor.py

F. CATATAN PENTING
------------------
- File keluaran tetap MP4.
- Algoritma buatan sendiri berada di pressvid_compressor.py.
- OpenCV hanya membaca/mendekode frame video.
- FFmpeg digunakan untuk encoding H.264 dan muxing MP4 sesuai izin proyek.
- Ukuran hasil dapat berbeda-beda. Tidak semua video pasti menjadi lebih kecil.
