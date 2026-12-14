import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation, rcParams
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch

from . import config as C
from .hmm import HMM
from .report_page import build

BG, INK, MUTE, RED, BASE, RULE = "#ffffff", "#141414", "#5d5d5d", "#c8211b", "#a09a94", "#e2e2e2"
rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
AM = FontProperties(family=["Ebrima", "Nyala", "DejaVu Sans"])
FPS = 15
OUT_DIR = C.OUT_DIR / "video"


def ease(t):
    t = min(max(t, 0), 1)
    return 1 - (1 - t) ** 3


def seg(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def title(fig, text, sub=None):
    fig.text(0.06, 0.88, text, fontsize=30, weight="bold", color=INK, va="top")
    if sub:
        fig.text(0.06, 0.80, sub, fontsize=15, color=MUTE, va="top")


def caption(fig, text):
    fig.text(0.06, 0.05, text, fontsize=15, color=INK, va="bottom")


def s_title(fig, t, D):
    a = seg(t, 0, 0.4)
    fig.text(0.06, 0.62, "Amharic part-of-speech tagging", fontsize=40, weight="bold", color=INK, alpha=a)
    fig.text(0.06, 0.52, "with a hidden Markov model and the Viterbi algorithm", fontsize=24, color=MUTE, alpha=a)
    fig.text(0.06, 0.36, "ተማሪዎቹ ትምህርት ጀመሩ ።", fontproperties=AM, fontsize=34, color=RED, alpha=seg(t, 0.3, 0.7))
    fig.text(0.06, 0.28, "N        N         V      PUNC", fontsize=20, color=INK, alpha=seg(t, 0.5, 0.9), family="Consolas")
    fig.text(0.06, 0.10, "NLP Assignment 2  ·  trained on WIC, applied to GPAC", fontsize=14, color=MUTE, alpha=a)


def s_data(fig, t, D):
    title(fig, "1. Data: the WIC corpus", "Walta Information Center news, manually POS-tagged; split by article (seed 42)")
    rows = {c["subset"]: c for c in D["corpus"]}
    ax = fig.add_axes([0.22, 0.22, 0.45, 0.45])
    names = ["train", "val", "test"]
    labels = ["Train (80%)", "Validation (10%)", "Test (10%)"]
    vals = [rows[n]["tokens"] for n in names]
    e = seg(t, 0.05, 0.6)
    ax.barh(labels[::-1], [v * e for v in vals[::-1]], color=[INK, INK, RED][::-1], height=0.55)
    for i, (lab, n) in enumerate(zip(labels[::-1], names[::-1])):
        ax.text(-2500, i, lab, ha="right", va="center", fontsize=14, weight="bold", color=INK)
        ax.text(vals[::-1][i] * e + 2500, i, f"{rows[n]['tokens']:,} tokens · {rows[n]['sentences']:,} sentences · "
                f"{rows[n]['articles']} articles", va="center", fontsize=13, color=INK, alpha=e)
    ax.set_xlim(0, max(vals) * 1.9)
    ax.axis("off")
    ov = rows["overall"]
    a = seg(t, 0.5, 0.8)
    for i, (big, small) in enumerate([(f"{ov['tokens']:,}", "tokens"), (f"{ov['sentences']:,}", "sentences"),
                                      (f"{D['n_tags']}", "POS tags kept")]):
        fig.text(0.8, 0.62 - i * 0.16, big, fontsize=34, weight="bold", color=RED if i == 0 else INK, alpha=a)
        fig.text(0.8, 0.575 - i * 0.16, small, fontsize=14, color=MUTE, alpha=a)
    caption(fig, "WIC has no sentence tags: a sentence ends at the Amharic full stop or '!'; no transition crosses sentences.")


def s_params(fig, t, D, model):
    title(fig, "2. Estimating π, A and B by counting", "Maximum likelihood with add-α smoothing, chosen on validation")
    ax = fig.add_axes([0.06, 0.12, 0.42, 0.62])
    order = sorted(range(len(model.tags)), key=lambda i: -model.counts["A"][i].sum())[:14]
    sub = model.A[order][:, order]
    ax.imshow(sub ** 0.5, cmap="Reds", vmin=0, vmax=1, alpha=seg(t, 0, 0.4))
    ax.set_xticks(range(len(order)), [model.tags[i] for i in order], rotation=90, fontsize=9)
    ax.set_yticks(range(len(order)), [model.tags[i] for i in order], fontsize=9)
    ax.set_title("A: P(next tag | previous tag), 14 most frequent tags", fontsize=11, color=MUTE)
    S = D["settings"]
    lines = [("π(t)", "share of sentences starting with t"),
             ("A(t′→t)", "C(t′,t) + α  /  C(t′,·) + α|T|"),
             ("B(t,w)", "C(t,w) + α  /  C(t) + α(|V|+U)"),
             ("<UNK>", "words seen ≤ k times; classes by first/last letter"),
             ("chosen", f"α = {S['alpha']}, k = {S['k']}, {S['unk_mode']} <UNK>, folding")]
    for i, (k, v) in enumerate(lines):
        a = seg(t, 0.15 + i * 0.12, 0.35 + i * 0.12)
        fig.text(0.54, 0.66 - i * 0.11, k, fontsize=17, weight="bold", color=RED if k == "chosen" else INK, alpha=a)
        fig.text(0.64, 0.66 - i * 0.11, v, fontsize=13, color=INK, alpha=a)


def s_viterbi(fig, t, D):
    W = D["worked"]
    words, V, bp, path, tags = W["words"], W["V"], W["bp"], W["path"], W["tags"]
    n, K = len(words), 6
    top = [sorted(range(len(tags)), key=lambda j: -V[i][j])[:K] for i in range(n)]
    title(fig, "3. Viterbi decoding, step by step", "“The students started school.”  Six best tags per word with log score Vᵢ(t)")
    ax = fig.add_axes([0.04, 0.1, 0.92, 0.6])
    ax.set_xlim(0, n)
    ax.set_ylim(K + 0.2, -1.1)
    ax.axis("off")
    col_t = [0.04, 0.18, 0.32, 0.46]
    back_t = [0.62, 0.70, 0.78, 0.86]
    bw, bh = 0.62, 0.62
    X = lambda i: i + 0.19
    for i, w in enumerate(words):
        a = seg(t, col_t[i], col_t[i] + 0.06)
        ax.text(X(i) + bw / 2, -0.75, w, fontproperties=AM, fontsize=22, ha="center", color=INK, alpha=a)
    for i in range(1, n):
        a = seg(t, col_t[i] + 0.03, col_t[i] + 0.1)
        for r, j in enumerate(top[i]):
            p = bp[i][j]
            if p in top[i - 1]:
                ax.plot([X(i - 1) + bw, X(i)], [top[i - 1].index(p) + bh / 2, r + bh / 2], color=BASE, lw=1, alpha=a * 0.8)
    on_path = set()
    for j in range(n):
        if t >= back_t[j]:
            on_path.add(n - 1 - j)
    for i in range(n):
        a = seg(t, col_t[i], col_t[i] + 0.06)
        for r, j in enumerate(top[i]):
            hit = i in on_path and path[i] == j
            ax.add_patch(FancyBboxPatch((X(i), r), bw, bh, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc=RED if hit else BG, ec=RED if hit else INK, lw=1.5, alpha=a))
            ax.text(X(i) + 0.05, r + bh / 2, tags[j], va="center", fontsize=12, weight="bold",
                    color="white" if hit else INK, alpha=a)
            ax.text(X(i) + bw - 0.05, r + bh / 2, f"{V[i][j]:.1f}", va="center", ha="right", fontsize=11,
                    color="white" if hit else MUTE, alpha=a)
    for i in range(1, n):
        if i in on_path and i - 1 in on_path:
            ax.plot([X(i - 1) + bw, X(i)], [top[i - 1].index(path[i - 1]) + bh / 2, top[i].index(path[i]) + bh / 2],
                    color=RED, lw=4, solid_capstyle="round")
    if t < col_t[1]:
        cap = "Initialisation:  V₁(t) = log π(t) + log B(t, w₁)"
    elif t < col_t[3] + 0.1:
        cap = "Recursion:  Vᵢ(t) = max over t′ of [Vᵢ₋₁(t′) + log A(t′→t)] + log B(t, wᵢ);  grey lines = backpointers"
    elif t < back_t[0]:
        cap = "Termination:  the best last tag is argmaxₜ V₄(t) = PUNC"
    elif t < 0.93:
        cap = "Backtracking:  follow the backpointers from right to left"
    else:
        cap = f"Output:  N  N  V  PUNC   (log P = {W['score']}),  matches a plain-Python hand trace exactly"
    caption(fig, cap)


def s_underflow(fig, t, D):
    U = D["underflow"]
    title(fig, "4. Why log space?", f"Multiplying probabilities along the path of one {U['n']}-token test article")
    ax = fig.add_axes([0.1, 0.16, 0.84, 0.58])
    pts = U["points"]
    k = max(2, int(len(pts) * seg(t, 0.05, 0.85)))
    xs = [p[0] for p in pts[:k]]
    ax.plot(xs, [p[1] for p in pts[:k]], color=RED, lw=2.5, label="sum of logs (what Viterbi uses)")
    fl = [(p[0], p[2]) for p in pts[:k] if p[2] is not None]
    ax.plot([a for a, _ in fl], [b for _, b in fl], color=INK, lw=2.5, label="raw product in float64")
    ax.axhline(-308, color=INK, ls=":", lw=1)
    ax.text(len(pts), -290, "float64 limit ≈ 10⁻³⁰⁸", ha="right", fontsize=12)
    if U["zero_at"] and k >= U["zero_at"]:
        ax.plot([U["zero_at"]], [-324], "o", color=INK)
        ax.annotate(f"raw product = 0.0 at token {U['zero_at']}", (U["zero_at"], -324), (U["zero_at"] + 160, -150),
                    fontsize=13, arrowprops=dict(arrowstyle="-", color=INK))
    ax.set_xlim(0, len(pts))
    ax.set_ylim(min(p[1] for p in pts) * 1.05, 60)
    ax.set_xlabel("tokens decoded")
    ax.set_ylabel("log₁₀ probability")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(loc="lower left", frameon=False, fontsize=12)
    caption(fig, f"The log score stays usable ({U['score']}) long after the product has underflowed to exactly 0.0.")


def s_results(fig, t, D):
    T = D["test"]
    h, b = T["hmm"], T["base"]
    title(fig, "5. Results on the WIC test set", f"{T['n']:,} held-out tokens; settings chosen on validation only")
    ax = fig.add_axes([0.2, 0.16, 0.55, 0.58])
    rows = [("Accuracy", "acc"), ("Macro F1", "macro"), ("Weighted F1", "weighted"),
            ("Known words", "known"), ("Unknown words", "unknown")][::-1]
    e = seg(t, 0.05, 0.6)
    for i, (lab, key) in enumerate(rows):
        ax.barh(i + 0.2, b[key] * e, height=0.36, color=BASE)
        ax.barh(i - 0.2, h[key] * e, height=0.36, color=RED)
        ax.text(h[key] * e + 0.01, i - 0.2, f"{100 * h[key]:.1f}%", va="center", fontsize=12, color=RED)
        ax.text(b[key] * e + 0.01, i + 0.2, f"{100 * b[key]:.1f}%", va="center", fontsize=12, color=MUTE)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=13)
    ax.set_xlim(0, 1.12)
    ax.set_xticks([])
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    a = seg(t, 0.55, 0.85)
    fig.text(0.79, 0.62, "HMM + Viterbi", color=RED, fontsize=15, weight="bold", alpha=a)
    fig.text(0.79, 0.57, "most-frequent-tag baseline", color=MUTE, fontsize=13, alpha=a)
    fig.text(0.79, 0.42, f"+{100 * (h['acc'] - b['acc']):.1f}", fontsize=36, weight="bold", color=INK, alpha=a)
    fig.text(0.79, 0.37, "points of accuracy, mostly\nfrom context on unknown words", fontsize=13, color=MUTE,
             alpha=a, va="top")


def s_gpac(fig, t, D):
    G, T = D["gpac"], D["test"]
    title(fig, "6. Applying the tagger to GPAC", f"{G['sentences']} sentences, {G['tokens']:,} tokens of general-purpose Amharic")
    ax = fig.add_axes([0.08, 0.5, 0.5, 0.2])
    e = seg(t, 0.05, 0.5)
    ax.barh([1, 0], [T["unk_share"] * e, G["unk_rate"] * e], color=[INK, RED], height=0.6)
    for y, v, lab in [(1, T["unk_share"], "WIC test"), (0, G["unk_rate"], "GPAC")]:
        ax.text(v * e + 0.01, y, f"{lab}: {100 * v:.1f}% unknown words", va="center", fontsize=14)
    ax.set_xlim(0, 0.8)
    ax.axis("off")
    s = G["samples"][0]
    a = seg(t, 0.45, 0.8)
    x = 0.08
    rend = fig.canvas.get_renderer()
    for w, tg, u in s:
        t1 = fig.text(x, 0.33, w, fontproperties=AM, fontsize=20, color=RED if u else INK, alpha=a)
        t2 = fig.text(x, 0.27, tg, fontsize=12, weight="bold", color=RED if u else MUTE, alpha=a)
        width = max(t1.get_window_extent(rend).width, t2.get_window_extent(rend).width)
        x += width / fig.bbox.width + 0.018
    fig.text(0.08, 0.20, "red = word unknown to the model", fontsize=12, color=MUTE, alpha=a)
    caption(fig, "Fiction, religious and opinion texts bring new words, first-person forms, spellings and punctuation.")


SHORT = {"Ambiguous known word": "Ambiguous known word", "Unknown word": "Unknown word (<UNK>)",
         "Rare gold tag": "Rare tag (< 300 training tokens)", "First-order limit": "First-order limit",
         "Tokenisation: multi-word or punctuation-glued token": "Tokenisation (multi-word tokens)"}


def s_errors(fig, t, D):
    title(fig, "7. Where the errors come from", "WIC test set; one error can have several causes")
    ax = fig.add_axes([0.42, 0.18, 0.5, 0.55])
    cats = D["err_cats"][::-1]
    e = seg(t, 0.05, 0.55)
    ax.barh(range(len(cats)), [c["share"] * e for c in cats], color=RED, height=0.55)
    for i, c in enumerate(cats):
        ax.text(c["share"] * e + 1, i, f"{c['share']:.0f}%", va="center", fontsize=13)
        fig.text(0.06, 0.18 + (i + 0.5) * 0.55 / len(cats), SHORT.get(c["name"].split(" (")[0], c["name"][:40]),
                 fontsize=15, va="center", color=INK)
    ax.set_xlim(0, 60)
    ax.axis("off")
    caption(fig, "Next steps: suffix-based unknown-word model, morphological segmentation, second-order HMM, CRF.")


def s_end(fig, t, D):
    T = D["test"]
    fig.text(0.06, 0.6, f"{100 * T['hmm']['acc']:.1f}% accuracy on Amharic news", fontsize=36, weight="bold", color=INK)
    fig.text(0.06, 0.5, "Everything reproduces with one command:", fontsize=18, color=MUTE)
    fig.text(0.06, 0.4, "python run_all.py", fontsize=26, family="Consolas", color=RED)
    fig.text(0.06, 0.3, 'python -m src.tagger --gui', fontsize=20, family="Consolas", color=INK)


def main():
    D = build()
    model = HMM.load(C.MODEL_DIR)
    scenes = [(s_title, 4), (s_data, 6), (lambda f, t, d: s_params(f, t, d, model), 6), (s_viterbi, 14),
              (s_underflow, 7), (s_results, 7), (s_gpac, 6), (s_errors, 6), (s_end, 4)]
    frames = [(fn, i / (sec * FPS - 1)) for fn, sec in scenes for i in range(sec * FPS)]
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=BG)

    def draw(k):
        fig.clf()
        fig.set_facecolor(BG)
        fn, t = frames[k]
        fn(fig, t, D)
        return []

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        import imageio_ffmpeg
        rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
    anim = animation.FuncAnimation(fig, draw, frames=len(frames), blit=False)
    if animation.writers.is_available("ffmpeg"):
        out = OUT_DIR / "amharic_pos_tagger.mp4"
        anim.save(out, writer=animation.FFMpegWriter(fps=FPS, bitrate=2500, extra_args=["-pix_fmt", "yuv420p"]))
    else:
        out = OUT_DIR / "amharic_pos_tagger.gif"
        anim.save(out, writer=animation.PillowWriter(fps=FPS))
    print("wrote", out, f"({len(frames) / FPS:.0f} s)")

    for name, (fn, t) in {"viterbi": (s_viterbi, 1.0), "results": (s_results, 1.0)}.items():
        draw_frame = frames.index(next(f for f in frames if f[0] is fn and f[1] >= t))
        draw(draw_frame)
        fig.savefig(OUT_DIR / f"frame_{name}.png", facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
