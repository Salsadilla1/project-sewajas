from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent

# ---------------------------------------------------------------------
# Sumber data aplikasi: folder dataset/
# ---------------------------------------------------------------------
DATASET_DIR = BASE_DIR / "dataset"
REGRESI_DIR = DATASET_DIR / "REGRESI"
DATA_BERSIH_DIR = DATASET_DIR / "DATA BERSIH"

POSSIBLE_REGRESI_PATHS = [
    REGRESI_DIR / "regresi_sewajas.xlsx",
    BASE_DIR / "regresi_sewajas.xlsx",
]

POSSIBLE_DATA_HARIAN_PATHS = [
    REGRESI_DIR / "perhitungan_prediksi_oktober_sewajas.xlsx",
    BASE_DIR / "perhitungan_prediksi_oktober_sewajas.xlsx",
]

POSSIBLE_DATA_BERSIH_PATHS = [
    DATA_BERSIH_DIR / "SiapMining_2401020164.xlsx",
    DATA_BERSIH_DIR / "DATA_BERSIH.xlsx",
]


def get_existing_path(paths):
    for p in paths:
        if p.exists():
            return str(p)
    return str(paths[0])


REGRESI_PATH = get_existing_path(POSSIBLE_REGRESI_PATHS)
DATA_HARIAN_PATH = get_existing_path(POSSIBLE_DATA_HARIAN_PATHS)
DATA_BERSIH_PATH = get_existing_path(POSSIBLE_DATA_BERSIH_PATHS)

# Grafik siap pakai dari hasil regresi (disalin juga ke frontend/public)
GRAFIK_REGRESI = {
    "m1": "M1_aktual_vs_prediksi_harian.png",
    "m2": "M2_evaluasi_model.png",
    "m3": "M3_tren_per_event.png",
    "m4": "M4_aktual_vs_prediksi_per_tanggal.png",
}

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*"
]
