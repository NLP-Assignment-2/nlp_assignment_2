import random
import sys
import time

import numpy as np

from src import config as C
from src import (demo, demo_site, download, error_analysis, evaluate, gpac, preprocess, report_page, tune,
                 worked_example)

STEPS = [
    ("Download raw data (skipped if present)", download.main),
    ("Task 1  preprocessing and article split", preprocess.main),
    ("Task 2  grid search on validation + final training", tune.main),
    ("Task 5  evaluation on the WIC test set", evaluate.main),
    ("Task 3  worked Viterbi example + underflow demo", worked_example.main),
    ("Task 4  tagger demonstration", demo.main),
    ("Task 6  GPAC application (+ manual evaluation if annotated)", gpac.main),
    ("Task 7  error candidates", error_analysis.main),
    ("Results page (outputs/results_page.html)", report_page.main),
    ("Presentation site (outputs/demo_site.html)", demo_site.main),
]

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    random.seed(C.SEED)
    np.random.seed(C.SEED)
    for name, fn in STEPS:
        t0 = time.time()
        print(f"\n=== {name} ===")
        fn()
        print(f"--- done in {time.time() - t0:.1f}s")
    print(f"\nAll outputs are in {C.OUT_DIR}, parameters in {C.MODEL_DIR}.")
