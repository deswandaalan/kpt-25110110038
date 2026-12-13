# Project PTS KPT - Use Case No. 11: Menu Gizi Seimbang Posyandu

- **Nama:** Mochamad Allan Deswanda
- **NIM:** 25110110038
- **Kelas:** Hybrid Class Sore & Sabtu
- **Use Case:** No. 11 - Menu gizi seimbang posyandu (Pencarian & kombinatorik)

## Ringkasan Metode
- Total kombinasi 5 dari 60 bahan pangan: C(60, 5) = 5.461.512 kombinasi per soal.
- Pembagian tugas paralel menggunakan **Combinatorial Unranking** agar tiap blok memiliki ukuran beban yang seimbang.
- Pengujian validasi dilakukan antara eksekusi serial (1 worker) dan paralel (multiprocessing) untuk memastikan biaya termurah, kombinasi leksikografis terkecil, jumlah kombinasi valid, dan checksum CRC-32 identik.

## Cara Menjalankan
Klik dua kali `JALANKAN_PTS.bat` (Windows) atau jalankan di terminal:
```bash
python gen_data.py
python solver_pts.py --n-soal 10 --workers 4 --blok 16
python benchmark_bonus.py
```

## Hasil Cek Benar (SEED = 25110110038, N = 10 Soal)
- **Daftar Biaya Termurah (Rp):** `[4618, 3509, 3702, 4164, 4015, 3528, 3982, 3789, 4550, 4087]`
- **Menu Terbaik (Indeks Bahan):** `(6, 17, 47, 56, 58)`
- **Jumlah Kombinasi Valid per Soal:** `2.338.913`
- **Checksum CRC-32:** `367409357` (`0x15e638cd`)

## Tabel Perbandingan Tantangan Bonus (56 Tugas pada Soal 0)
| Metode Pemotongan | Tugas Tercepat (ms) | Tugas Terlama (ms) | Rasio Ketimpangan |
| :--- | :---: | :---: | :---: |
| Pemotongan Bahan Pertama (c0 = 0..55) | 0.02 | 364.53 | 18653.8x |
| Pemotongan Combinatorial Unranking | 38.66 | 159.03 | 4.1x |
