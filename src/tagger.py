import argparse
import sys

from . import config as C
from .hmm import HMM
from .text_utils import split_sentences, tokenise


def tag_text(model, text):
    result = []
    for sent in split_sentences(tokenise(text), ends=tuple(C.SENT_END)):
        tags, unk = model.tag(sent)
        syms = model.emission_matrix(sent)[2]
        result.append([(w, t, s if u else "") for w, t, u, s in zip(sent, tags, unk, syms)])
    return result


def format_result(result):
    lines = []
    for i, sent in enumerate(result, 1):
        lines.append(f"Sentence {i}")
        width = max(len(w) for w, _, _ in sent) + 2
        for w, t, u in sent:
            mark = f"  <- unknown, mapped to {u}" if u else ""
            lines.append(f"  {w:<{width}}{t:<8}{mark}")
    return "\n".join(lines)


def run_gui(model):
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("Amharic POS tagger (HMM + Viterbi)")
    root.geometry("760x560")
    font = ("Nyala", 15)

    tk.Label(root, text="Type or paste Amharic text:", font=("Segoe UI", 11)).pack(anchor="w", padx=10, pady=(10, 0))
    entry = tk.Text(root, height=4, font=font, wrap="word")
    entry.pack(fill="x", padx=10)

    cols = ("sent", "word", "tag", "unk")
    tree = ttk.Treeview(root, columns=cols, show="headings")
    for c, label, w in zip(cols, ("Sentence", "Word", "Predicted tag", "Unknown word (<UNK> symbol)"),
                           (80, 260, 120, 260)):
        tree.heading(c, text=label); tree.column(c, width=w, anchor="w")
    style = ttk.Style(); style.configure("Treeview", font=font, rowheight=30)
    tree.tag_configure("unk", background="#fff2cc")

    status = tk.Label(root, text=f"Model: {len(model.tags)} tags, {len(model.vocab)} words, "
                                 f"settings {model.settings()}", font=("Segoe UI", 9), fg="#555")

    def do_tag(_=None):
        tree.delete(*tree.get_children())
        n_tok = n_unk = 0
        for i, sent in enumerate(tag_text(model, entry.get("1.0", "end")), 1):
            for w, t, u in sent:
                tree.insert("", "end", values=(i, w, t, u), tags=("unk",) if u else ())
                n_tok += 1; n_unk += bool(u)
        status.config(text=f"{n_tok} tokens, {n_unk} unknown (highlighted)")

    bar = tk.Frame(root); bar.pack(fill="x", padx=10, pady=6)
    tk.Button(bar, text="Tag", width=12, command=do_tag).pack(side="left")
    tk.Button(bar, text="Clear", width=12,
              command=lambda: (entry.delete("1.0", "end"), tree.delete(*tree.get_children()))).pack(side="left", padx=6)
    tree.pack(fill="both", expand=True, padx=10)
    status.pack(anchor="w", padx=10, pady=4)
    entry.bind("<Control-Return>", do_tag)
    root.mainloop()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Amharic HMM POS tagger")
    ap.add_argument("text", nargs="?", help="Amharic text to tag")
    ap.add_argument("--file", help="tag the contents of a UTF-8 text file")
    ap.add_argument("--gui", action="store_true", help="open the graphical interface")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    model = HMM.load(C.MODEL_DIR)
    if args.gui:
        run_gui(model)
    elif args.file:
        with open(args.file, encoding="utf-8") as f:
            print(format_result(tag_text(model, f.read())))
    elif args.text:
        print(format_result(tag_text(model, args.text)))
    else:
        print("Enter Amharic text (empty line to quit).")
        for line in sys.stdin:
            if not line.strip():
                break
            print(format_result(tag_text(model, line)))


if __name__ == "__main__":
    main()
