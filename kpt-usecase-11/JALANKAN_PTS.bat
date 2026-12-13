@echo off
cd /d "%~dp0"
echo === Menjalankan PTS KPT Use Case 11 (NIM: 25110110038) ===
python solver_pts.py --n-soal 10 --workers 4 --blok 16
echo.
echo === Menjalankan Benchmark Tantangan Bonus ===
python benchmark_bonus.py
echo.
pause
