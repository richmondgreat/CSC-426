"""
Simple GUI Calculator
Supports: +, -, /, \\ (floor div), *, ^, %, C (Clear)
Built with Python tkinter
"""

import tkinter as tk
from tkinter import font as tkfont
import math


# ─── Colour palette ────────────────────────────────────────────────────────────
BG          = "#1A1A2E"   # deep navy – window background
DISP_BG     = "#16213E"   # darker panel for the display
DISP_FG     = "#E0E0E0"   # digit colour in display
EXPR_FG     = "#7C83A8"   # smaller expression / history line

BTN_NUM     = "#0F3460"   # number buttons
BTN_NUM_FG  = "#E0E0E0"
BTN_NUM_ACT = "#1A4A8A"   # hover / active

BTN_OP      = "#533483"   # operator buttons (purple accent)
BTN_OP_FG   = "#FFFFFF"
BTN_OP_ACT  = "#6B44A8"

BTN_SPEC    = "#E94560"   # C / = buttons (red-pink)
BTN_SPEC_FG = "#FFFFFF"
BTN_SPEC_ACT= "#FF5C78"

RADIUS      = 10          # corner radius for rounded buttons


# ─── Helpers ───────────────────────────────────────────────────────────────────
def rounded_button(parent, text, bg, fg, active_bg, cmd, **grid_kwargs):
    """Create a flat tkinter Button styled to look rounded via padx/pady."""
    btn = tk.Button(
        parent,
        text=text,
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground=fg,
        relief="flat",
        borderwidth=0,
        cursor="hand2",
        command=cmd,
        font=("Segoe UI", 16, "bold"),
        padx=0,
        pady=0,
    )
    btn.grid(**grid_kwargs, sticky="nsew", padx=5, pady=5)
    return btn


# ─── Calculator logic ──────────────────────────────────────────────────────────
class Calculator:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Calculator")
        root.configure(bg=BG)
        root.resizable(False, False)

        self._expr   = ""   # what the user has typed so far
        self._result = ""   # last computed result shown large

        self._build_ui()
        self._bind_keyboard()

    # ── UI construction ────────────────────────────────────────────────────────
    def _build_ui(self):
        root = self.root

        # ── Display ──────────────────────────────────────────────────────────
        disp_frame = tk.Frame(root, bg=DISP_BG, padx=16, pady=12)
        disp_frame.grid(row=0, column=0, columnspan=4, sticky="nsew",
                        padx=12, pady=(12, 4))

        # small expression line (top of display)
        self._expr_var = tk.StringVar(value="")
        expr_lbl = tk.Label(
            disp_frame, textvariable=self._expr_var,
            bg=DISP_BG, fg=EXPR_FG,
            font=("Segoe UI", 12), anchor="e", justify="right"
        )
        expr_lbl.pack(fill="x")

        # large result / current number line (bottom of display)
        self._result_var = tk.StringVar(value="0")
        result_lbl = tk.Label(
            disp_frame, textvariable=self._result_var,
            bg=DISP_BG, fg=DISP_FG,
            font=("Segoe UI", 32, "bold"), anchor="e", justify="right"
        )
        result_lbl.pack(fill="x")

        # ── Button grid ───────────────────────────────────────────────────────
        btn_frame = tk.Frame(root, bg=BG)
        btn_frame.grid(row=1, column=0, columnspan=4, sticky="nsew",
                       padx=8, pady=(0, 12))

        for c in range(4):
            btn_frame.columnconfigure(c, weight=1, minsize=70)
        for r in range(6):
            btn_frame.rowconfigure(r, weight=1, minsize=60)

        # Row 0 – specials / ops
        rounded_button(btn_frame, "C",   BTN_SPEC, BTN_SPEC_FG, BTN_SPEC_ACT,
                       self._clear,             row=0, column=0)
        rounded_button(btn_frame, "⌫",  BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       self._backspace,          row=0, column=1)
        rounded_button(btn_frame, "%",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("%"), row=0, column=2)
        rounded_button(btn_frame, "÷",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("/"), row=0, column=3)

        # Row 1 – 7 8 9 ×
        for i, ch in enumerate("789"):
            rounded_button(btn_frame, ch, BTN_NUM, BTN_NUM_FG, BTN_NUM_ACT,
                           lambda c=ch: self._append(c), row=1, column=i)
        rounded_button(btn_frame, "×",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("*"), row=1, column=3)

        # Row 2 – 4 5 6 −
        for i, ch in enumerate("456"):
            rounded_button(btn_frame, ch, BTN_NUM, BTN_NUM_FG, BTN_NUM_ACT,
                           lambda c=ch: self._append(c), row=2, column=i)
        rounded_button(btn_frame, "−",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("-"), row=2, column=3)

        # Row 3 – 1 2 3 +
        for i, ch in enumerate("123"):
            rounded_button(btn_frame, ch, BTN_NUM, BTN_NUM_FG, BTN_NUM_ACT,
                           lambda c=ch: self._append(c), row=3, column=i)
        rounded_button(btn_frame, "+",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("+"), row=3, column=3)

        # Row 4 – ^ \\ 0 .
        rounded_button(btn_frame, "^",   BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("**"), row=4, column=0)
        rounded_button(btn_frame, "\\",  BTN_OP,   BTN_OP_FG,   BTN_OP_ACT,
                       lambda: self._append("//"), row=4, column=1)
        rounded_button(btn_frame, "0",   BTN_NUM, BTN_NUM_FG, BTN_NUM_ACT,
                       lambda: self._append("0"),  row=4, column=2)
        rounded_button(btn_frame, ".",   BTN_NUM, BTN_NUM_FG, BTN_NUM_ACT,
                       lambda: self._append("."),  row=4, column=3)

        # Row 5 – = spanning all 4 columns
        eq_btn = tk.Button(
            btn_frame, text="=",
            bg=BTN_SPEC, fg=BTN_SPEC_FG,
            activebackground=BTN_SPEC_ACT, activeforeground=BTN_SPEC_FG,
            relief="flat", borderwidth=0, cursor="hand2",
            command=self._evaluate,
            font=("Segoe UI", 18, "bold"),
        )
        eq_btn.grid(row=5, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)

    # ── Keyboard bindings ──────────────────────────────────────────────────────
    def _bind_keyboard(self):
        bindings = {
            "<Key>": self._key_press,
            "<Return>": lambda e: self._evaluate(),
            "<KP_Enter>": lambda e: self._evaluate(),
            "<BackSpace>": lambda e: self._backspace(),
            "<Escape>": lambda e: self._clear(),
        }
        for seq, cb in bindings.items():
            self.root.bind(seq, cb)

    def _key_press(self, event: tk.Event):
        ch = event.char
        allowed = set("0123456789+-*/.%^\\()")
        if ch in allowed:
            # translate caret → ** and backslash → //
            if ch == "^":
                self._append("**")
            elif ch == "\\":
                self._append("//")
            else:
                self._append(ch)

    # ── Logic ──────────────────────────────────────────────────────────────────
    def _append(self, token: str):
        """Add a token to the current expression."""
        self._expr += token
        # Show the raw expression but replace ** → ^ and // → \\ for readability
        self._expr_var.set(self._pretty(self._expr))
        self._result_var.set(token if not self._expr[:-len(token)] else self._pretty(self._expr))

    def _clear(self):
        self._expr = ""
        self._expr_var.set("")
        self._result_var.set("0")

    def _backspace(self):
        # If the last token is ** or // (two chars), remove both
        if self._expr.endswith("**") or self._expr.endswith("//"):
            self._expr = self._expr[:-2]
        else:
            self._expr = self._expr[:-1]
        display = self._pretty(self._expr) if self._expr else "0"
        self._result_var.set(display)
        self._expr_var.set("")

    def _evaluate(self):
        expr = self._expr.strip()
        if not expr:
            return
        try:
            # Safety: only allow numbers and safe operators
            allowed_chars = set("0123456789+-*/.%() ")
            clean = expr.replace("**", "ˆ").replace("//", "÷")
            for ch in clean:
                if ch not in allowed_chars and ch not in "ˆ÷":
                    raise ValueError(f"Disallowed character: {ch}")

            result = eval(expr, {"__builtins__": {}}, {})  # sandboxed eval

            # Format nicely
            if isinstance(result, float):
                if result == int(result) and abs(result) < 1e15:
                    result_str = str(int(result))
                else:
                    result_str = f"{result:.10g}"
            else:
                result_str = str(result)

            self._expr_var.set(self._pretty(expr) + " =")
            self._result_var.set(result_str)
            self._expr = result_str   # allow chaining

        except ZeroDivisionError:
            self._result_var.set("÷ by 0")
            self._expr = ""
            self._expr_var.set(self._pretty(expr))
        except Exception:
            self._result_var.set("Error")
            self._expr = ""
            self._expr_var.set(self._pretty(expr))

    @staticmethod
    def _pretty(expr: str) -> str:
        """Replace internal operators with display symbols."""
        return expr.replace("**", "^").replace("//", "\\")


# ─── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()

    # Centre on screen
    root.update_idletasks()
    w, h = 360, 560
    x = (root.winfo_screenwidth()  - w) // 2
    y = (root.winfo_screenheight() - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    app = Calculator(root)
    root.mainloop()
