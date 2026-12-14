import shutil
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OWNERS = {
    "blen": [
        ".gitignore", "README.md", "PROJECT_DESCRIPTION.md", "TEAM_PLAN.md", "requirements.txt", "run_all.py",
        "tools/team_files.py", "src/__init__.py", "src/config.py",
        "src/viterbi.py", "src/worked_example.py", "outputs/viterbi_worked_example.md",
        "src/tagger.py", "src/demo.py", "data/demo_sentences.txt", "outputs/tagger_demo.md",
        "src/demo_site.py", "src/demo_site_template.html", "tests/check_demo_site.js", "outputs/demo_site.html",
        "report/*",
    ],
    "hayat": [
        "src/download.py", "src/text_utils.py", "src/preprocess.py", "docs/wic_format.md",
        "data/raw/WIC_LICENSE.txt", "data/processed/*.tsv",
        "outputs/corpus_summary.csv", "outputs/tag_inventory.csv", "outputs/preprocessing_log.*",
    ],
    "eleni": [
        "src/hmm.py", "src/tune.py", "models/*", "outputs/validation_grid.*",
        "outputs/figures/A_heatmap.png", "docs/task_explanations.md",
    ],
    "sinisini": [
        "src/evaluate.py", "src/baseline.py", "src/metrics.py", "src/report_utils.py",
        "src/report_page.py", "src/page_template.html", "outputs/results_page.html",
        "outputs/test_*", "outputs/figures/test_confusion_matrix.png",
    ],
    "feven": [
        "src/gpac.py", "data/gpac/*", "outputs/gpac_report.md",
        "src/error_analysis.py", "outputs/error_candidates.md", "docs/error_analysis.md",
        "src/make_video.py", "outputs/video/*",
    ],
}

IGNORED = ["data/raw/wic.vert.gz", "data/raw/gpac_chunks/*", "*__pycache__*", "*.pyc", ".git/*",
           ".vscode/*", ".idea/*", ".claude/*"]


def project_files(base: Path):
    for p in sorted(base.rglob("*")):
        rel = p.relative_to(base).as_posix()
        if p.is_file() and not any(fnmatch(rel, g) for g in IGNORED):
            yield rel


def owner_of(rel):
    return [n for n, pats in OWNERS.items() if any(fnmatch(rel, g) for g in pats)]


def check(base=ROOT):
    bad = 0
    count = {n: 0 for n in OWNERS}
    for rel in project_files(base):
        o = owner_of(rel)
        if len(o) != 1:
            print(f"{'NO OWNER' if not o else 'SEVERAL OWNERS ' + ','.join(o)}: {rel}")
            bad += 1
        else:
            count[o[0]] += 1
    for n, c in count.items():
        print(f"{n:<9} {c:>3} files")
    print("OK: every file has exactly one owner" if not bad else f"{bad} problem(s)")
    return bad


def files_of(name, base=ROOT):
    return [rel for rel in project_files(base) if owner_of(rel) == [name]]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        sys.exit(1 if check() else 0)
    name = sys.argv[2].lower()
    if name not in OWNERS:
        sys.exit(f"unknown name {name!r}; use one of {', '.join(OWNERS)}")
    if cmd == "list":
        print("\n".join(files_of(name)))
    elif cmd == "copy":
        src, dst = Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve()
        files = files_of(name, src)
        for rel in files:
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / rel, dst / rel)
        print(f"copied {len(files)} files for {name} into {dst}")
    else:
        sys.exit("usage: python tools/team_files.py check | list <name> | copy <name> <from> <to>")
