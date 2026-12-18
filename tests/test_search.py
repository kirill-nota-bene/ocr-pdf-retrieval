import tempfile
import unittest
from pathlib import Path

import pymupdf

from retrieval.ocr_dpr import Retriever


class SearchTest(unittest.TestCase):
    def test_scan_and_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with pymupdf.open() as doc:
                page = doc.new_page(width=700, height=180)
                page.insert_text((30, 80), "Срок гарантии на оборудование составляет два года.",
                                 fontname="arial", fontfile="C:/Windows/Fonts/arial.ttf", fontsize=21)
                page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(root / "scan.png")
                with pymupdf.open() as pdf:
                    pdf.new_page().insert_text((30, 80), "The library opens on Monday.")
                    pdf.new_page(width=700, height=180).insert_image(page.rect, filename=str(root / "scan.png"))
                    pdf.save(root / "manual.pdf")
            engine = Retriever()
            index = root / "index.npz"
            self.assertEqual(engine.build(root, index), 3)
            hits = engine.search(index, "Как долго действует гарантийное обслуживание?", 2)
            self.assertEqual({h["page"] for h in hits}, {1, 2})
            for hit in hits:
                self.assertEqual(hit["mode"], "ocr")
                self.assertIn("два года", hit["text"])
            self.assertEqual(engine.search(index, "When can I borrow books?")[0]["mode"], "text")
            for method in ("bm25", "hybrid"):
                hit = engine.search(index, "library Monday", k=1, method=method)[0]
                self.assertEqual((hit["page"], hit["mode"]), (1, "text"))
            self.assertEqual(engine.search(index, "несуществующееслово", method="bm25"), [])
