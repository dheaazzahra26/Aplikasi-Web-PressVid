"""Pengujian sederhana untuk library algoritma kompresi PressVid."""

import unittest

import numpy as np

from pressvid_compressor import PRESETS, compress_frame


class TestPressVidCompressor(unittest.TestCase):
    def setUp(self):
        # Contoh frame kecil dengan tiga kanal warna BGR.
        self.frame = np.array(
            [
                [[0, 50, 100], [150, 200, 255]],
                [[25, 75, 125], [175, 225, 250]],
            ],
            dtype=np.uint8,
        )

    def test_preset_tersedia(self):
        self.assertEqual(set(PRESETS.keys()), {"small", "balanced", "quality"})

    def test_bentuk_dan_tipe_frame_tetap(self):
        hasil = compress_frame(self.frame, 5)
        self.assertEqual(hasil.shape, self.frame.shape)
        self.assertEqual(hasil.dtype, np.uint8)

    def test_jumlah_tingkat_warna_dibatasi(self):
        for bits in (5, 6, 7):
            hasil = compress_frame(self.frame, bits)
            batas_tingkat = 2 ** bits
            for kanal in range(3):
                jumlah_nilai_unik = np.unique(hasil[:, :, kanal]).size
                self.assertLessEqual(jumlah_nilai_unik, batas_tingkat)

    def test_8_bit_mengembalikan_nilai_asli(self):
        hasil = compress_frame(self.frame, 8)
        np.testing.assert_array_equal(hasil, self.frame)
        self.assertIsNot(hasil, self.frame)

    def test_bit_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            compress_frame(self.frame, 9)

    def test_frame_tidak_valid_ditolak(self):
        frame_satu_kanal = np.zeros((2, 2), dtype=np.uint8)
        with self.assertRaises(ValueError):
            compress_frame(frame_satu_kanal, 5)


if __name__ == "__main__":
    unittest.main()
