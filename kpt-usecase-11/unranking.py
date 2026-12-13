from typing import List

MAX_N = 65
MAX_K = 6
COMB = [[0] * (MAX_K + 1) for _ in range(MAX_N + 1)]
for n in range(MAX_N + 1):
    COMB[n][0] = 1
    for k in range(1, min(n, MAX_K) + 1):
        COMB[n][k] = COMB[n - 1][k - 1] + COMB[n - 1][k]

TOTAL_KOMBINASI = COMB[60][5]  # 5.461.512 kombinasi per soal


def unrank_combination(rank: int, n: int = 60, k: int = 5) -> List[int]:
    """Mengubah indeks kombinasi rank (0..5.461.511) menjadi tuple terurut [c0, c1, c2, c3, c4]."""
    if rank < 0 or rank >= COMB[n][k]:
        raise ValueError(f"Rank {rank} di luar batas [0, {COMB[n][k] - 1}]")
    comb = []
    x = 0
    for i in range(k):
        rem = k - 1 - i
        while True:
            count = COMB[n - 1 - x][rem]
            if rank < count:
                comb.append(x)
                x += 1
                break
            rank -= count
            x += 1
    return comb
