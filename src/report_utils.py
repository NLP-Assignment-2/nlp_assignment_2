import pandas as pd


def write_tsv(df: pd.DataFrame, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(map(str, df.columns)) + "\n")
        for row in df.itertuples(index=False):
            f.write("\t".join(str(v) for v in row) + "\n")


def to_md(df: pd.DataFrame, index=True, floatfmt="{:.4f}") -> str:
    df = df.reset_index() if index else df
    def fmt(v):
        if isinstance(v, float):
            return floatfmt.format(v)
        return str(v).replace("|", "\\|")
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in df.itertuples(index=False):
        out.append("| " + " | ".join(fmt(v) for v in row) + " |")
    return "\n".join(out)
