#!/usr/bin/env python3
"""Expense Tracker CLI - track daily spending with SQLite, no dependencies."""
import argparse, math, sqlite3, sys
from datetime import date
from pathlib import Path

DB = Path(__file__).with_name("expenses.db")

def connect():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL NOT NULL CHECK(amount > 0),
        category TEXT NOT NULL,
        note TEXT DEFAULT '',
        day TEXT NOT NULL)""")
    return con

def add(args):
    if not math.isfinite(args.amount) or args.amount <= 0:
        print("Error: amount must be greater than zero.", file=sys.stderr)
        raise SystemExit(2)
    if not args.category.strip():
        print("Error: category must not be empty.", file=sys.stderr)
        raise SystemExit(2)
    con = connect()
    con.execute("INSERT INTO expenses(amount,category,note,day) VALUES(?,?,?,?)",
                (args.amount, args.category, args.note, args.day or date.today().isoformat()))
    con.commit(); print(f"Added {args.amount:.2f} EGP - {args.category}")

def list_expenses(args):
    con = connect()
    rows = con.execute("SELECT id,day,category,amount,note FROM expenses ORDER BY day DESC,id DESC LIMIT ?",
                       (args.limit,)).fetchall()
    if not rows: print("No expenses yet."); return
    for r in rows: print(f"#{r[0]} {r[1]} {r[2]:<15} {r[3]:>9.2f} EGP  {r[4]}")

def report(args):
    con = connect()
    rows = con.execute("""SELECT category,SUM(amount),COUNT(*) FROM expenses
        WHERE substr(day,1,7)=? GROUP BY category ORDER BY SUM(amount) DESC""",
        (args.month,)).fetchall()
    total = sum(r[1] for r in rows)
    print(f"Report for {args.month} - total {total:.2f} EGP")
    for cat, amount, count in rows:
        print(f"{cat:<15} {amount:>9.2f} EGP  ({count} entries, {amount/total*100:.1f}%)")

def delete(args):
    con = connect()
    cur = con.execute("DELETE FROM expenses WHERE id=?", (args.id,))
    con.commit(); print("Deleted." if cur.rowcount else "Not found.")

def positive_int(text):
    """argparse type: only whole numbers above zero (a negative LIMIT in
    SQLite silently means 'no limit', so it must never reach the query)."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a whole number: {text!r}")
    if value <= 0:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return value

def build_parser():
    p = argparse.ArgumentParser(description="Track your daily expenses")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("amount", type=float); a.add_argument("category")
    a.add_argument("--note", default=""); a.add_argument("--day"); a.set_defaults(fn=add)
    l = sub.add_parser("list"); l.add_argument("--limit", type=positive_int, default=20); l.set_defaults(fn=list_expenses)
    r = sub.add_parser("report"); r.add_argument("--month", default=date.today().strftime("%Y-%m")); r.set_defaults(fn=report)
    d = sub.add_parser("delete"); d.add_argument("id", type=int); d.set_defaults(fn=delete)
    return p

def main():
    args = build_parser().parse_args(); args.fn(args)

if __name__ == "__main__":
    main()
