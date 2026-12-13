import json
import multiprocessing as mp
import time
from pathlib import Path

from gen_data import NIM_SEED, generate_dataset
from solver_pts import evaluasi_blok
from unranking import COMB, TOTAL_KOMBINASI


def worker_timed(args):
    t0 = time.perf_counter()
    res = evaluasi_blok(args)
    dt = time.perf_counter() - t0
    return res, dt


def ukur_metode(dataset, workers: int = 4):
    s = dataset["soal"][0]
    harga = tuple(s["harga"])
    gizi_cols = tuple([b["gizi"][j] for b in dataset["bahan"]] for j in range(5))
    min_gizi = tuple(dataset["min_gizi"])
    max_gizi = tuple(dataset["max_gizi"])

    tasks_bahan_pertama = []
    offset = 0
    for c0 in range(56):
        count = COMB[59 - c0][4]
        tasks_bahan_pertama.append((0, offset, offset + count, harga, gizi_cols, min_gizi, max_gizi))
        offset += count

    jumlah_blok = 56
    ukuran = (TOTAL_KOMBINASI + jumlah_blok - 1) // jumlah_blok
    tasks_unranking = []
    for b in range(jumlah_blok):
        st = b * ukuran
        en = min(TOTAL_KOMBINASI, st + ukuran)
        tasks_unranking.append((0, st, en, harga, gizi_cols, min_gizi, max_gizi))

    hasil = {}
    for nama, tasks in [("Bahan Pertama", tasks_bahan_pertama), ("Unranking", tasks_unranking)]:
        with mp.Pool(processes=workers) as pool:
            out = pool.map(worker_timed, tasks)
        durasi = [x[1] for x in out]
        hasil[nama] = {
            "min_ms": min(durasi) * 1000,
            "max_ms": max(durasi) * 1000,
            "rasio": max(durasi) / max(min(durasi), 1e-9),
        }

    print("| Metode Pemotongan | Tugas Tercepat (ms) | Tugas Terlama (ms) | Rasio Ketimpangan |")
    print("| :--- | :---: | :---: | :---: |")
    for nama, m in hasil.items():
        print(f"| {nama} | {m['min_ms']:.2f} | {m['max_ms']:.2f} | {m['rasio']:.1f}x |")


if __name__ == "__main__":
    data_file = Path("data/dataset_kpt11.json")
    dataset = json.load(open(data_file)) if data_file.exists() else generate_dataset(1, NIM_SEED)
    ukur_metode(dataset, workers=4)
