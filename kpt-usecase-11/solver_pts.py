import argparse
import json
import multiprocessing as mp
import time
import zlib
from pathlib import Path
from typing import Dict, List, Tuple

from gen_data import NIM_SEED, generate_dataset
from unranking import TOTAL_KOMBINASI, unrank_combination

INF_BIAYA = 10**18


def evaluasi_blok(args: Tuple) -> Tuple[int, int, Tuple[int, ...], int]:
    soal_id, start_rank, end_rank, harga, gizi_cols, min_gizi, max_gizi = args
    e_arr, p_arr, l_arr, k_arr, b_arr = gizi_cols
    min_e, min_p, min_l, min_k, min_b = min_gizi
    max_e, max_p, max_l, max_k, max_b = max_gizi

    best_cost = INF_BIAYA
    best_comb = None
    valid_count = 0

    comb = unrank_combination(start_rank, 60, 5)
    c0, c1, c2, c3, c4 = comb
    sisa = end_rank - start_rank

    while sisa > 0:
        h0123 = harga[c0] + harga[c1] + harga[c2] + harga[c3]
        e0123 = e_arr[c0] + e_arr[c1] + e_arr[c2] + e_arr[c3]
        p0123 = p_arr[c0] + p_arr[c1] + p_arr[c2] + p_arr[c3]
        l0123 = l_arr[c0] + l_arr[c1] + l_arr[c2] + l_arr[c3]
        k0123 = k_arr[c0] + k_arr[c1] + k_arr[c2] + k_arr[c3]
        b0123 = b_arr[c0] + b_arr[c1] + b_arr[c2] + b_arr[c3]

        if (
            e0123 <= max_e
            and p0123 <= max_p
            and l0123 <= max_l
            and k0123 <= max_k
            and b0123 <= max_b
        ):
            max_c4_steps = 60 - c4
            steps = max_c4_steps if max_c4_steps <= sisa else sisa

            for idx4 in range(c4, c4 + steps):
                te = e0123 + e_arr[idx4]
                if te < min_e or te > max_e:
                    continue
                tp = p0123 + p_arr[idx4]
                if tp < min_p or tp > max_p:
                    continue
                tl = l0123 + l_arr[idx4]
                if tl < min_l or tl > max_l:
                    continue
                tk = k0123 + k_arr[idx4]
                if tk < min_k or tk > max_k:
                    continue
                tb = b0123 + b_arr[idx4]
                if tb < min_b or tb > max_b:
                    continue

                valid_count += 1
                total_harga = h0123 + harga[idx4]
                cand = (c0, c1, c2, c3, idx4)
                if total_harga < best_cost or (
                    total_harga == best_cost and (best_comb is None or cand < best_comb)
                ):
                    best_cost = total_harga
                    best_comb = cand

            sisa -= steps
        else:
            max_c4_steps = 60 - c4
            steps = max_c4_steps if max_c4_steps <= sisa else sisa
            sisa -= steps

        if sisa <= 0:
            break

        if c3 < 58:
            c3 += 1
            c4 = c3 + 1
        elif c2 < 57:
            c2 += 1
            c3 = c2 + 1
            c4 = c3 + 1
        elif c1 < 56:
            c1 += 1
            c2 = c1 + 1
            c3 = c2 + 1
            c4 = c3 + 1
        elif c0 < 55:
            c0 += 1
            c1 = c0 + 1
            c2 = c1 + 1
            c3 = c2 + 1
            c4 = c3 + 1
        else:
            break

    return (soal_id, best_cost, best_comb, valid_count)


def buat_tugas_blok(dataset: Dict, jumlah_blok_per_soal: int) -> List[Tuple]:
    gizi_cols = (
        [b["gizi"][0] for b in dataset["bahan"]],
        [b["gizi"][1] for b in dataset["bahan"]],
        [b["gizi"][2] for b in dataset["bahan"]],
        [b["gizi"][3] for b in dataset["bahan"]],
        [b["gizi"][4] for b in dataset["bahan"]],
    )
    min_gizi = tuple(dataset["min_gizi"])
    max_gizi = tuple(dataset["max_gizi"])

    ukuran_blok = (TOTAL_KOMBINASI + jumlah_blok_per_soal - 1) // jumlah_blok_per_soal
    tasks = []
    for s in dataset["soal"]:
        soal_id = s["soal_id"]
        harga = tuple(s["harga"])
        for b_idx in range(jumlah_blok_per_soal):
            start = b_idx * ukuran_blok
            if start >= TOTAL_KOMBINASI:
                break
            end = min(TOTAL_KOMBINASI, start + ukuran_blok)
            tasks.append((soal_id, start, end, harga, gizi_cols, min_gizi, max_gizi))
    return tasks


def selesaikan(dataset: Dict, workers: int = 4, blok_per_soal: int = 16):
    tasks = buat_tugas_blok(dataset, blok_per_soal)
    t0 = time.perf_counter()

    if workers <= 1:
        hasil_blok = [evaluasi_blok(t) for t in tasks]
    else:
        with mp.Pool(processes=workers) as pool:
            hasil_blok = pool.map(evaluasi_blok, tasks)

    agregat = {
        s["soal_id"]: {"best_cost": INF_BIAYA, "best_comb": None, "valid_count": 0}
        for s in dataset["soal"]
    }
    for soal_id, cost, comb, cnt in hasil_blok:
        st = agregat[soal_id]
        st["valid_count"] += cnt
        if comb is not None:
            if cost < st["best_cost"] or (
                cost == st["best_cost"] and (st["best_comb"] is None or comb < st["best_comb"])
            ):
                st["best_cost"] = cost
                st["best_comb"] = comb

    elapsed = time.perf_counter() - t0

    daftar_biaya_termurah = []
    for s in dataset["soal"]:
        sid = s["soal_id"]
        biaya = agregat[sid]["best_cost"] if agregat[sid]["best_comb"] is not None else -1
        daftar_biaya_termurah.append(biaya)

    payload_cs = ",".join(str(x) for x in daftar_biaya_termurah).encode("utf-8")
    cs_crc32 = zlib.crc32(payload_cs) & 0xFFFFFFFF

    return agregat, daftar_biaya_termurah, cs_crc32, elapsed


def main():
    parser = argparse.ArgumentParser(description="PTS KPT Use Case 11 - Menu Gizi Seimbang Posyandu")
    parser.add_argument("--n-soal", type=int, default=10, help="Jumlah soal N")
    parser.add_argument("--workers", type=int, default=4, help="Jumlah proses worker")
    parser.add_argument("--blok", type=int, default=16, help="Jumlah blok unranking per soal")
    args = parser.parse_args()

    data_file = Path("data/dataset_kpt11.json")
    if not data_file.exists():
        dataset = generate_dataset(n_soal=args.n_soal, seed=NIM_SEED)
    else:
        with open(data_file, "r", encoding="utf-8") as f:
            dataset = json.load(f)
        if len(dataset["soal"]) != args.n_soal:
            dataset = generate_dataset(n_soal=args.n_soal, seed=NIM_SEED)

    _, biaya_serial, cs_serial, waktu_serial = selesaikan(dataset, workers=1, blok_per_soal=args.blok)
    agregat_par, biaya_par, cs_par, waktu_par = selesaikan(
        dataset, workers=args.workers, blok_per_soal=args.blok
    )

    assert biaya_serial == biaya_par, "ERROR: Hasil serial dan paralel berbeda!"
    assert cs_serial == cs_par, "ERROR: Checksum serial dan paralel berbeda!"

    speedup = waktu_serial / waktu_par if waktu_par > 0 else 0.0
    efisiensi = (speedup / args.workers) * 100.0

    print("=== HASIL CEK BENAR (USE CASE 11 | NIM: 25110110038) ===")
    for sid in sorted(agregat_par.keys()):
        st = agregat_par[sid]
        print(
            f"Soal {sid:02d} | Biaya Termurah: Rp {st['best_cost']:,} | "
            f"Menu Terbaik: {st['best_comb']} | Kombinasi Valid: {st['valid_count']:,}"
        )

    print("-" * 60)
    print(f"Daftar Biaya Termurah : {biaya_par}")
    print(f"Checksum (CRC-32)     : {cs_par} (0x{cs_par:08x})")
    print(f"Waktu Serial (1W)     : {waktu_serial:.3f} detik")
    print(f"Waktu Paralel ({args.workers}W)    : {waktu_par:.3f} detik")
    print(f"Speedup               : {speedup:.2f}x (Efisiensi: {efisiensi:.1f}%)")


if __name__ == "__main__":
    main()
