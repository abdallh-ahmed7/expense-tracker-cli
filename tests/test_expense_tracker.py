"""Starter tests for expense-tracker-cli. Run: python3 -m unittest -v
Point EXPENSE_TRACKER at the repo copy; uses a temp DB, touches nothing real."""
import importlib.util, os, pathlib, sys, tempfile, unittest

SRC = os.environ.get("EXPENSE_TRACKER", str(pathlib.Path(__file__).resolve().parent.parent / "expense_tracker.py"))
spec = importlib.util.spec_from_file_location("expense_tracker", SRC)
et = importlib.util.module_from_spec(spec); spec.loader.exec_module(et)

class Args:  # minimal stand-in for argparse namespace
    def __init__(self, **kw): self.__dict__.update(kw)

class TestExpenseTracker(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        et.DB = pathlib.Path(self.tmp.name) / "test.db"
    def tearDown(self): self.tmp.cleanup()

    def test_add_and_list(self):
        et.add(Args(amount=75.5, category="food", note="test", day="2026-12-22"))
        con = et.connect()
        rows = con.execute("SELECT amount,category FROM expenses").fetchall()
        self.assertEqual(rows, [(75.5, "food")])

    def test_negative_amount_rejected_without_traceback(self):
        with self.assertRaises(SystemExit) as cm:
            et.add(Args(amount=-50, category="food", note="", day=None))
        self.assertEqual(cm.exception.code, 2)

    def test_zero_and_nan_rejected(self):
        for bad in (0, float("nan"), float("inf")):
            with self.assertRaises(SystemExit):
                et.add(Args(amount=bad, category="food", note="", day=None))

    def test_empty_category_rejected(self):
        with self.assertRaises(SystemExit):
            et.add(Args(amount=10, category="  ", note="", day=None))

if __name__ == "__main__":
    unittest.main()
