# Python Calculator

A desktop calculator built in Python with Tkinter — no third-party
packages needed. Made by **Shraddha Shukla**.

![Python Calculator running](screenshot.png)

## Run it

You need Python 3.10 or newer (Tkinter ships with Python).

```bash
git clone https://github.com/shraddhashukla10-2/python-calculator.git
cd python-calculator
python calculator.py
```

On some Linux systems Tkinter is a separate package:
`sudo apt install python3-tk`.

## What it does

- Addition, subtraction, multiplication, division, powers (`^`),
  percent (`%`), brackets, square root (`√`), square (`x²`) and
  sign change (`±`)
- Live result preview while you type, plus a history line showing the
  last calculation
- Full keyboard support: digits, `+ - * / ^ % ( )`, **Enter** for `=`,
  **Backspace** to delete, **Esc** to clear
- Friendly errors instead of crashes — for example, dividing by zero
  shows "Cannot divide by zero"

## How it works

The maths is kept separate from the window so it can be tested:

- `calc_core.py` — a small, safe expression parser (recursive descent).
  It never uses `eval`, so only numbers and calculator operators are
  accepted; anything else is rejected with a clear error.
- `calculator.py` — the Tkinter window: display, buttons and keyboard
  handling. It calls `calc_core.evaluate()` for every calculation.
- `tests/test_calc_core.py` — unit tests for the parser and formatter.

Operator precedence is the usual mathematical order, powers are
right-associative (`2^3^2 = 512`), and `%` is a percent key
(`50% = 0.5`, `200 × 10% = 20`).

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
