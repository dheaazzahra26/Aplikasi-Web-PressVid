"""Library algoritma kompresi visual buatan tim PressVid.

Modul ini hanya menangani algoritma pengurangan informasi warna pada frame.
Modul ini TIDAK membaca file video, membuat website, atau melakukan encoding
H.264/MP4. Bagian-bagian tersebut ditangani oleh komponen lain di app.py.

NumPy digunakan sebagai alat bantu untuk mengolah array angka/piksel.
Rumus kuantisasinya ditulis sendiri di dalam fungsi compress_frame().
"""

import numpy as np


# Pengaturan ini menentukan seberapa banyak warna yang dipertahankan.
# Angka bit yang lebih kecil berarti tingkat warna lebih sedikit dan
# penyederhanaan warna lebih kuat.
PRESETS = {
    "small": {
        "label": "Ukuran lebih kecil",
        "bits_per_channel": 5,
        "algorithm_label": "Kuantisasi 5-bit per kanal warna",
        "description": "Setiap kanal warna disederhanakan menjadi 32 tingkat nilai.",
    },
    "balanced": {
        "label": "Seimbang",
        "bits_per_channel": 6,
        "algorithm_label": "Kuantisasi 6-bit per kanal warna",
        "description": "Setiap kanal warna disederhanakan menjadi 64 tingkat nilai.",
    },
    "quality": {
        "label": "Kualitas lebih tinggi",
        "bits_per_channel": 7,
        "algorithm_label": "Kuantisasi 7-bit per kanal warna",
        "description": "Setiap kanal warna disederhanakan menjadi 128 tingkat nilai.",
    },
}


def compress_frame(frame, bits_per_channel):
    """Sederhanakan warna pada satu frame menggunakan algoritma PressVid.

    Parameter:
        frame: satu frame video BGR dengan tipe data 8-bit (uint8).
        bits_per_channel: jumlah bit warna yang dipertahankan (1 sampai 8).

    Langkah algoritma:
        1. Hitung jumlah tingkat warna: 2 pangkat bits_per_channel.
        2. Kelompokkan nilai piksel 0-255 ke tingkat warna yang tersedia.
        3. Ubah indeks kelompok menjadi nilai warna 0-255 kembali.

    Hasil:
        Frame baru dengan ukuran dan jumlah kanal yang sama, tetapi pilihan
        nilai warnanya lebih sedikit. Hasil frame inilah yang nanti dikirim
        ke FFmpeg untuk encoding H.264 dan muxing MP4.
    """
    if not isinstance(frame, np.ndarray):
        raise TypeError("Frame harus berupa array NumPy.")

    if frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError(
            "Frame harus berupa gambar 8-bit dengan 3 kanal warna (BGR)."
        )

    if not isinstance(bits_per_channel, int) or not 1 <= bits_per_channel <= 8:
        raise ValueError("Bit warna harus berupa bilangan bulat dari 1 sampai 8.")

    # 8-bit berarti seluruh 256 tingkat warna masih dipertahankan.
    if bits_per_channel == 8:
        return frame.copy()

    # Tahap 1: tentukan jumlah tingkat warna yang akan digunakan.
    jumlah_tingkat = 1 << bits_per_channel  # sama dengan 2 ** bits_per_channel

    # Gunakan uint16 agar perkalian tidak melampaui batas angka uint8.
    nilai_awal = frame.astype(np.uint16)

    # Tahap 2: kelompokkan nilai warna ke indeks tingkat yang tersedia.
    indeks_tingkat = (nilai_awal * jumlah_tingkat) // 256

    # Tahap 3: ubah indeks menjadi nilai warna perwakilan pada rentang 0-255.
    nilai_hasil = (
        indeks_tingkat * 255 + (jumlah_tingkat - 1) // 2
    ) // (jumlah_tingkat - 1)

    return np.clip(nilai_hasil, 0, 255).astype(np.uint8)
