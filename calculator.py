"""Python Calculator — a desktop calculator built with Tkinter.

Run it with:

    python calculator.py

No third-party packages are needed; Tkinter ships with Python.
The maths lives in ``calc_core.py`` and is covered by the tests in
``tests/``. The display never uses ``eval``.
"""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import font as tkfont

from calc_core import CalculatorError, evaluate, format_result

# Colours — dark, calm, one accent.
BG = "#17191d"
DISPLAY_BG = "#101216"
KEY_BG = "#24272e"
KEY_BG_HOVER = "#2e323b"
OPERATOR_BG = "#2b2f38"
ACCENT = "#f59e0b"       # equals key / operator text
TEXT = "#f5f5f4"
MUTED = "#a8a29e"
ERROR = "#f87171"

# (label, value inserted / action, kind)
# kind: number | operator | action | equals
BUTTONS: list[list[tuple[str, str, str]]] = [
    [("C", "clear", "action"), ("(", "(", "operator"), (")", ")", "operator"), ("DEL", "backspace", "action")],
    [("√", "sqrt", "operator"), ("x²", "square", "operator"), ("%", "%", "operator"), ("÷", "/", "operator")],
    [("7", "7", "number"), ("8", "8", "number"), ("9", "9", "number"), ("×", "*", "operator")],
    [("4", "4", "number"), ("5", "5", "number"), ("6", "6", "number"), ("−", "-", "operator")],
    [("1", "1", "number"), ("2", "2", "number"), ("3", "3", "number"), ("+", "+", "operator")],
    [("±", "negate", "action"), ("0", "0", "number"), (".", ".", "number"), ("=", "equals", "equals")],
]

DISPLAY_SYMBOLS = {"*": "×", "/": "÷", "-": "−"}


class CalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Python Calculator")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.expression = ""
        self.just_evaluated = False

        self._build_display()
        self._build_buttons()
        self._bind_keys()
        self._refresh()

        # Centre on screen.
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    # ------------------------------------------------------------------ UI
    def _build_display(self) -> None:
        frame = tk.Frame(self, bg=DISPLAY_BG, padx=20, pady=18)
        frame.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 10))

        self.history_label = tk.Label(
            frame, text="", anchor="e", bg=DISPLAY_BG, fg=MUTED,
            font=tkfont.Font(family="DejaVu Sans", size=13),
        )
        self.history_label.pack(fill="x")

        self.display_label = tk.Label(
            frame, text="0", anchor="e", bg=DISPLAY_BG, fg=TEXT,
            font=tkfont.Font(family="DejaVu Sans", size=34, weight="bold"),
        )
        self.display_label.pack(fill="x", pady=(4, 0))

        self.preview_label = tk.Label(
            frame, text="", anchor="e", bg=DISPLAY_BG, fg=ACCENT,
            font=tkfont.Font(family="DejaVu Sans", size=15),
        )
        self.preview_label.pack(fill="x")

    def _build_buttons(self) -> None:
        frame = tk.Frame(self, bg=BG, padx=14)
        frame.grid(row=1, column=0, pady=(0, 14))
        button_font = tkfont.Font(family="DejaVu Sans", size=17)
        button_font_bold = tkfont.Font(family="DejaVu Sans", size=17, weight="bold")

        for row, row_buttons in enumerate(BUTTONS):
            for col, (label, value, kind) in enumerate(row_buttons):
                if kind == "equals":
                    bg, fg, font = ACCENT, "#17191d", button_font_bold
                elif kind == "operator":
                    bg, fg, font = OPERATOR_BG, ACCENT, button_font_bold
                elif kind == "action":
                    bg, fg, font = OPERATOR_BG, ERROR if label == "C" else TEXT, button_font
                else:
                    bg, fg, font = KEY_BG, TEXT, button_font
                button = tk.Button(
                    frame, text=label, width=5, height=2, bd=0,
                    bg=bg, fg=fg, font=font, cursor="hand2",
                    activebackground=KEY_BG_HOVER, activeforeground=fg,
                    command=lambda v=value: self.press(v),
                )
                button.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

    def _bind_keys(self) -> None:
        self.bind("<Key>", self._on_key)
        self.bind("<Return>", lambda _e: self.press("equals"))
        self.bind("<KP_Enter>", lambda _e: self.press("equals"))
        self.bind("<Escape>", lambda _e: self.press("clear"))
        self.bind("<BackSpace>", lambda _e: self.press("backspace"))

    def _on_key(self, event: tk.Event) -> None:
        char = event.char
        if char in "0123456789.+-*/^%()":
            self.press(char)

    # -------------------------------------------------------------- logic
    def press(self, value: str) -> None:
        if value == "clear":
            self.expression = ""
            self.history_label.config(text="")
            self.just_evaluated = False
        elif value == "backspace":
            self.expression = self.expression[:-1]
            self.just_evaluated = False
        elif value == "equals":
            self._equals()
            return
        elif value == "negate":
            self._apply_to_current(lambda n: -n)
        elif value == "sqrt":
            def square_root(n: float) -> float:
                if n < 0:
                    raise CalculatorError("Cannot take √ of a negative number")
                return math.sqrt(n)

            self._apply_to_current(square_root)
        elif value == "square":
            self._apply_to_current(lambda n: n * n)
        else:
            if self.just_evaluated and (value.isdigit() or value in ".("):
                self.expression = ""
                self.history_label.config(text="")
            self.just_evaluated = False
            self.expression += value
        self._refresh()

    def _current_value(self) -> float:
        if not self.expression:
            raise CalculatorError("Nothing to calculate")
        return evaluate(self.expression)

    def _apply_to_current(self, func) -> None:
        try:
            result = func(self._current_value())
        except CalculatorError as error:
            self._show_error(str(error))
            return
        self.history_label.config(text=self._pretty(self.expression))
        self.expression = format_result(result)
        self.just_evaluated = True

    def _equals(self) -> None:
        if not self.expression:
            return
        try:
            result = evaluate(self.expression)
        except CalculatorError as error:
            self._show_error(str(error))
            return
        self.history_label.config(text=self._pretty(self.expression) + " =")
        self.expression = format_result(result)
        self.just_evaluated = True
        self._refresh()

    def _show_error(self, message: str) -> None:
        self.display_label.config(text="Error", fg=ERROR)
        self.preview_label.config(text=message, fg=ERROR)
        self.expression = ""
        self.just_evaluated = True

    # ------------------------------------------------------------- display
    @staticmethod
    def _pretty(expression: str) -> str:
        for raw, symbol in DISPLAY_SYMBOLS.items():
            expression = expression.replace(raw, symbol)
        return expression

    def _refresh(self) -> None:
        self.display_label.config(
            text=self._pretty(self.expression) or "0", fg=TEXT)
        preview = ""
        if self.expression and not self.just_evaluated:
            try:
                preview = "= " + format_result(evaluate(self.expression))
            except CalculatorError:
                preview = ""
        self.preview_label.config(text=preview, fg=ACCENT)


def main() -> None:
    CalculatorApp().mainloop()


if __name__ == "__main__":
    main()
