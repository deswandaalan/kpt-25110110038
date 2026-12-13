import json
import random
from pathlib import Path

NIM_SEED = 25110110038


def buat_rng(seed_base: int, soal_idx: int = None) -> random.Random:
    if soal_idx is None:
        return random.Random(seed_base)
    return random.Random(f"{seed_base}:{soal_idx}")


def generate_dataset(n_soal: int = 10, seed: int = NIM_SEED, out_dir: str = "data"):
    rng = buat_rng(seed)

    bahan = []
    for idx in range(60):
        harga_dasar = rng.randint(500, 8000)
        energi = rng.randint(60, 260)
        protein = rng.randint(2, 22)
        lemak = rng.randint(1, 16)
        karbo = rng.randint(5, 55)
        zat_besi = rng.randint(1, 8)
        bahan.append({
            "id": idx,
            "harga_dasar": harga_dasar,
            "gizi": [energi, protein, lemak, karbo, zat_besi]
        })

    batas_gizi = {
        "energi": (550, 950),
        "protein": (35, 75),
        "lemak": (20, 55),
        "karbohidrat": (90, 190),
        "zat_besi": (14, 30),
    }
    min_gizi = [batas_gizi[k][0] for k in ["energi", "protein", "lemak", "karbohidrat", "zat_besi"]]
    max_gizi = [batas_gizi[k][1] for k in ["energi", "protein", "lemak", "karbohidrat", "zat_besi"]]

    soal_list = []
    for i in range(n_soal):
        rng_i = buat_rng(seed, i)
        harga_soal = []
        for b in bahan:
            faktor = rng_i.uniform(0.75, 1.35)
            h_baru = int(round(b["harga_dasar"] * faktor))
            h_baru = max(500, min(8000, h_baru))
            harga_soal.append(h_baru)
        soal_list.append({
            "soal_id": i,
            "harga": harga_soal
        })

    dataset = {
        "nim": seed,
        "jumlah_bahan": 60,
        "ukuran_menu": 5,
        "min_gizi": min_gizi,
        "max_gizi": max_gizi,
        "bahan": bahan,
        "soal": soal_list,
    }

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(out_dir) / "dataset_kpt11.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

    print(f"Dataset berhasil dibuat di {out_path} ({n_soal} soal, SEED={seed})")
    return dataset


if __name__ == "__main__":
    generate_dataset(n_soal=10)
