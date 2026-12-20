# Expense Tracker CLI

A small Python command-line tool to track daily expenses. Uses only the
standard library (SQLite), so there is nothing to install.

**Live web version:** https://abdallh-ahmed7.github.io/expense-tracker-cli/

## Usage

```bash
python expense_tracker.py add 50 food --note "lunch"
python expense_tracker.py add 120 transport
python expense_tracker.py list
python expense_tracker.py report            # current month, by category
python expense_tracker.py report --month 2026-12
python expense_tracker.py delete 3
```

Expenses are stored in `expenses.db` next to the script.

## Roadmap
- [ ] Monthly budget limit with a warning when exceeded
- [ ] Export to CSV
- [ ] Charts in the terminal
