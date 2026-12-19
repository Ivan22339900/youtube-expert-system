"""Interfejs graficzny (tkinter). Zawiera wylacznie widgety i obsluge zdarzen:
pytania, odpowiedzi i opisy pochodza z bazy wiedzy (CLIPS) i plikow JSON.

Odpowiedzi jednokrotnego wyboru - przyciski radiowe, wielokrotnego - pola
wyboru (checkboxy). Rozwijane listy nie sa uzywane.
"""
import tkinter as tk
import webbrowser
from tkinter import font as tkfont
from tkinter import ttk
from typing import Callable, Dict, Optional
from urllib.parse import quote_plus

from .dialog import Dialog
from .texts import LANGUAGES, Texts

SEARCH_URL = "https://www.youtube.com/results?search_query="


class ScrollFrame(ttk.Frame):
    """Ramka z pionowym paskiem przewijania."""

    def __init__(self, parent):
        super().__init__(parent)
        self._canvas = tk.Canvas(self, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self.inner = ttk.Frame(self._canvas)
        self.inner.bind("<Configure>", lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._window = self._canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self._canvas.bind("<Configure>", lambda e: self._canvas.itemconfigure(self._window, width=e.width))
        self._canvas.configure(yscrollcommand=scrollbar.set)
        self._canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._canvas.bind_all("<MouseWheel>", self._on_wheel)

    def _on_wheel(self, event):
        self._canvas.yview_scroll(int(-event.delta / 120), "units")


class App(tk.Tk):
    def __init__(self, dialog: Dialog, load_texts: Callable[[str], Texts], lang: str = "pl"):
        super().__init__()
        self.dialog = dialog
        self._load_texts = load_texts
        self.lang_var = tk.StringVar(value=lang)
        self.texts: Texts = load_texts(lang)
        self.geometry("860x640")
        self.minsize(640, 480)

        base = tkfont.nametofont("TkDefaultFont")
        self.font_question = base.copy()
        self.font_question.configure(size=base.cget("size") + 4, weight="bold")
        self.font_bold = base.copy()
        self.font_bold.configure(weight="bold")

        self._build_frames()
        self.render()

    # ------------------------------------------------------------ szkielet
    def _build_frames(self):
        self.header = ttk.Frame(self, padding=(16, 10))
        self.header.pack(fill="x")
        self.section_label = ttk.Label(self.header, font=self.font_bold)
        self.section_label.pack(side="left")
        self.lang_buttons: Dict[str, ttk.Radiobutton] = {}
        for code in reversed(LANGUAGES):
            button = ttk.Radiobutton(self.header, value=code, variable=self.lang_var,
                                     command=self._on_language)
            button.pack(side="right", padx=4)
            self.lang_buttons[code] = button

        ttk.Separator(self).pack(fill="x")
        self.body = ttk.Frame(self, padding=(24, 16))
        self.body.pack(fill="both", expand=True)

        ttk.Separator(self).pack(fill="x")
        self.footer = ttk.Frame(self, padding=(16, 10))
        self.footer.pack(fill="x")
        self.back_button = ttk.Button(self.footer, command=self._on_back)
        self.back_button.pack(side="left")
        self.restart_button = ttk.Button(self.footer, command=self._on_restart)
        self.restart_button.pack(side="left", padx=8)
        self.next_button = ttk.Button(self.footer, command=self._on_next)
        self.next_button.pack(side="right")
        self.message = ttk.Label(self.footer, foreground="#b00020")
        self.message.pack(side="right", padx=12)

    # ------------------------------------------------------------ rysowanie
    def render(self):
        t = self.texts
        self.title(t.ui("title"))
        for code, button in self.lang_buttons.items():
            button.configure(text=t.ui(f"lang_{code}"))
        self.back_button.configure(text=t.ui("back"),
                                   state="normal" if self.dialog.history else "disabled")
        self.restart_button.configure(text=t.ui("restart"))
        self.next_button.configure(text=t.ui("next"))
        self.message.configure(text="")
        for widget in self.body.winfo_children():
            widget.destroy()

        question = self.dialog.current()
        if question is None:
            self.section_label.configure(text="")
            self.next_button.pack_forget()
            self._render_results()
        else:
            if not self.next_button.winfo_ismapped():
                self.next_button.pack(side="right", before=self.message)
            self._render_question(question)

    def _render_question(self, question):
        t = self.texts
        text, options = t.question(question.id)
        self.section_label.configure(
            text=f"{t.ui('section')}: {t.section(question.section)}   |   "
                 f"{t.ui('question_n', n=self.dialog.question_number)}")
        ttk.Label(self.body, text=text, font=self.font_question, wraplength=760,
                  justify="left").pack(anchor="w", pady=(0, 6))
        ttk.Label(self.body, text=t.ui("pick_many" if question.choice == "multiple" else "pick_one"),
                  foreground="#555555").pack(anchor="w", pady=(0, 14))

        self._multi_vars: Dict[str, tk.BooleanVar] = {}
        self._single_var = tk.StringVar(value="")
        self._options = [value for value, _ in options]
        for value, label in options:
            if question.choice == "multiple":
                var = tk.BooleanVar(value=False)
                self._multi_vars[value] = var
                ttk.Checkbutton(self.body, text=label, variable=var).pack(anchor="w", pady=4)
            else:
                ttk.Radiobutton(self.body, text=label, value=value,
                                variable=self._single_var).pack(anchor="w", pady=4)
        self._current_choice = question.choice

    def _render_results(self):
        t = self.texts
        ttk.Label(self.body, text=t.ui("results_title"), font=self.font_question).pack(anchor="w", pady=(0, 8))
        scroll = ScrollFrame(self.body)
        scroll.pack(fill="both", expand=True)
        area = scroll.inner

        groups = self.dialog.recommendations()
        if not groups:
            ttk.Label(area, text=t.ui("no_results")).pack(anchor="w")
        for section, recs in groups:
            ttk.Label(area, text=t.section(section), font=self.font_bold,
                      foreground="#444444").pack(anchor="w", pady=(10, 2))
            for rec in recs:
                info = t.channel(rec.channel)
                row = ttk.Frame(area)
                row.pack(fill="x", pady=3)
                ttk.Label(row, text=str(info["name"]), font=self.font_bold).pack(side="left")
                if info["search"]:
                    ttk.Button(row, text=t.ui("open_youtube"),
                               command=lambda n=str(info["name"]): webbrowser.open(SEARCH_URL + quote_plus(n))
                               ).pack(side="right")
                if info["note"]:
                    ttk.Label(area, text=str(info["note"]), wraplength=720,
                              foreground="#555555").pack(anchor="w", padx=12)

        ttk.Label(area, text=t.ui("your_answers"), font=self.font_bold,
                  foreground="#444444").pack(anchor="w", pady=(18, 2))
        for question_id, values in self.dialog.history:
            question_text, _ = t.question(question_id)
            labels = ", ".join(t.option_label(question_id, v) for v in values)
            ttk.Label(area, text=f"{question_text}  {t.ui('arrow')}  {labels}", wraplength=720,
                      justify="left").pack(anchor="w", padx=12, pady=1)

    # ------------------------------------------------------------ zdarzenia
    def _on_next(self):
        if self._current_choice == "multiple":
            values = [v for v in self._options if self._multi_vars[v].get()]
        else:
            values = [self._single_var.get()] if self._single_var.get() else []
        if not values:
            self.message.configure(text=self.texts.ui("need_choice"))
            return
        self.dialog.answer(values)
        self.render()

    def _on_back(self):
        self.dialog.back()
        self.render()

    def _on_restart(self):
        self.dialog.restart()
        self.render()

    def _on_language(self):
        self.texts = self._load_texts(self.lang_var.get())
        self.render()
