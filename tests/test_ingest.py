import unittest
from pathlib import Path

from node_hierarchy.ingest import IngestError, ingest, load_text_file


class IngestTests(unittest.TestCase):
    def test_load_text_file(self) -> None:
        p = Path("outputs/test_input.txt")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("hello world", encoding="utf-8")
        self.assertEqual(load_text_file(p), "hello world")

    def test_ingest_invalid_source_type(self) -> None:
        with self.assertRaises(IngestError):
            ingest("x", "unknown")

    def test_youtube_invalid_url(self) -> None:
        with self.assertRaises(IngestError):
            ingest("https://example.com/not-youtube", "youtube")


if __name__ == "__main__":
    unittest.main()
