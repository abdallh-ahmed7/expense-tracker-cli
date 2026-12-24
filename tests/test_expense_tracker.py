"""Starter tests for expense-tracker-cli. Run: python3 -m unittest -v
Point EXPENSE_TRACKER at the repo copy; uses a temp DB, touches nothing real."""
import contextlib, importlib.util, io, os, pathlib, sys, tempfile, unittest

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

    def _seed_two_months(self):
        et.add(Args(amount=100, category="food", note="", day="2026-12-01"))
        et.add(Args(amount=50, category="food", note="", day="2026-12-15"))
        et.add(Args(amount=30, category="transport", note="", day="2026-12-20"))
        et.add(Args(amount=999, category="food", note="", day="2026-11-30"))

    def test_report_totals_and_month_filter(self):
        self._seed_two_months()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            et.report(Args(month="2026-12"))
        text = out.getvalue()
        self.assertIn("total 180.00 EGP", text)      # November's 999 excluded
        self.assertIn("food", text)
        self.assertIn("150.00", text)                # food summed across entries
        self.assertIn("83.3%", text)                 # 150 / 180
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            et.report(Args(month="2026-11"))
        self.assertIn("total 999.00 EGP", out.getvalue())

    def test_delete_existing_and_missing(self):
        self._seed_two_months()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            et.delete(Args(id=1))
            et.delete(Args(id=12345))
        self.assertEqual(out.getvalue().splitlines(), ["Deleted.", "Not found."])
        rows = et.connect().execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        self.assertEqual(rows, 3)

    def test_list_limit_must_be_positive(self):
        parser = et.build_parser()
        self.assertEqual(parser.parse_args(["list", "--limit", "5"]).limit, 5)
        for bad in ("-1", "0", "2.5", "abc"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    parser.parse_args(["list", "--limit", bad])
            self.assertEqual(cm.exception.code, 2)

if __name__ == "__main__":
    unittest.main()
