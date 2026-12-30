import sqlite3
import tempfile
import unittest
from pathlib import Path
from src.generate_data import generate, SCHEMA

class GeneratorSmokeTest(unittest.TestCase):
    def test_create_and_preserve_existing(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/"test.sqlite"
            counts=generate(out, 1000, 42)
            self.assertEqual(set(counts), set(SCHEMA))
            self.assertGreater(counts["raw_sales"],0)
            with sqlite3.connect(out) as conn:
                self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0],"ok")
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM raw_stores").fetchone()[0],152)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0],counts["raw_sales"])
                stores = {r[0] for r in conn.execute("SELECT DISTINCT store_id FROM raw_store_calendar WHERE business_date='2026-12-29'")}
                observed = {r[0] for r in conn.execute("SELECT DISTINCT store_id FROM raw_sales WHERE sale_timestamp LIKE '2026-12-29%'")}
                self.assertEqual(len(stores - observed), 12)
            with self.assertRaises(FileExistsError):
                generate(out,1000,42)

if __name__=="__main__":
    unittest.main()
