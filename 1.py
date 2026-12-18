import argparse
from pathlib import Path

from retrieval.ocr_dpr import Retriever
from retrieval.paths import INDEXES


def main():
    parser = argparse.ArgumentParser(description="Поиск по PDF и сканам")
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("index")
    build.add_argument("source", type=Path)
    build.add_argument("--force-ocr", action="store_true")
    search = commands.add_parser("search")
    search.add_argument("question")
    search.add_argument("-k", type=int, default=5)
    search.add_argument("--method", choices=("dpr", "bm25", "hybrid"), default="dpr")
    for sub in (build, search):
        sub.add_argument("--index", type=Path, default=INDEXES / "index.npz")
    args = parser.parse_args()
    try:
        engine = Retriever()
        if args.action == "index":
            count = engine.build(args.source, args.index, args.force_ocr)
            print(f"В индексе {args.index} фрагментов — {count}")
        else:
            hits = engine.search(args.index, args.question, args.k, method=args.method)
            if not hits:
                print("Совпадений нет.")
            for hit in hits:
                print(f"{hit['score']:.4f}  {hit['path']}  стр. {hit['page']} ({hit['mode']})")
                print(hit["text"], end="\n\n")
    except Exception as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
