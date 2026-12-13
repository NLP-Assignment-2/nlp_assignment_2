from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT / "data" / "raw"
WIC_RAW = RAW_DIR / "wic.vert.gz"
GPAC_CHUNK_DIR = RAW_DIR / "gpac_chunks"

PROC_DIR = ROOT / "data" / "processed"
GPAC_DIR = ROOT / "data" / "gpac"

MODEL_DIR = ROOT / "models"
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"

SEED = 42
SPLIT_SHARES = (0.8, 0.1, 0.1)

ALPHAS = [1.0, 0.1, 0.01, 0.001]
KS = [1, 2]
UNK_MODES = ["single", "classes"]
NORMALISATIONS = ["none", "homophone"]

SENT_END = {"።", "!", "?", "፧"}

GPAC_N_APPLICATION = 600
GPAC_N_MANUAL = 25
GPAC_MIN_LEN, GPAC_MAX_LEN = 4, 40

for d in (PROC_DIR, GPAC_DIR, MODEL_DIR, OUT_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)
