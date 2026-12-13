import urllib.request

from . import config as C

WIC_URLS = [
    "https://nlp.fi.muni.cz/projects/habit/download/wic.vert.gz",
    "https://lindat.mff.cuni.cz/repository/server/api/core/bitstreams/"
    "66fa0d6f-1557-4476-828c-d4dad2c3769d/content",
]
GPAC_URL = ("https://drive.usercontent.google.com/download?"
            "id=1jEOAORylTBAiNKes_JerD6gFF7cnLFyr&export=download&confirm=t")
GPAC_SIZE = 1014 * 1024 * 1024
CHUNK = 2 * 1024 * 1024
HEADERS = {"User-Agent": "amharic-pos-coursework/1.0"}


def fetch(url, path, byte_range=None):
    headers = dict(HEADERS)
    if byte_range:
        headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1]}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    C.RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not C.WIC_RAW.exists():
        for url in WIC_URLS:
            try:
                fetch(url, C.WIC_RAW); print("downloaded", C.WIC_RAW); break
            except Exception as e:
                print("failed", url, e)
    C.GPAC_CHUNK_DIR.mkdir(parents=True, exist_ok=True)
    for i in range(5):
        path = C.GPAC_CHUNK_DIR / f"chunk{i}.txt"
        if path.exists() and path.stat().st_size == CHUNK:
            continue
        start = int(GPAC_SIZE * (2 * i + 1) / 10)
        fetch(GPAC_URL, path, (start, start + CHUNK - 1))
        print("downloaded", path, path.stat().st_size, "bytes from offset", start)


if __name__ == "__main__":
    main()
