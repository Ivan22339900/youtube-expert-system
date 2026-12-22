import json
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import ttk

from inference import Dialog

BASE_DIR = Path(__file__).resolve().parent


class Texts:
    def __init__(self, lang):
        with open(BASE_DIR / f"texts_{lang}.json", encoding="utf-8") as file:
            self.data = json.load(file)

    def ui(self, key, **values):
        text = self.data["ui"].get(key, key)
        return text.format(**values) if values else text

    def section(self, section):
        return self.data["sections"].get(section, section)

    def question(self, question):
        item = self.data["questions"][question]
        return item["text"], list(item["options"].items())

    def channel(self, channel):
        return self.data["channels"][channel]


class App(tk.Tk):
    def __init__(self, dialog, lang):
        super().__init__()
        self.dialog = dialog
        self.lang = tk.StringVar(value=lang)
        self.texts = Texts(lang)
        self.geometry("860x640")
        self.minsize(640, 480)

        base = tkfont.nametofont("TkDefaultFont")
        self.question_font = base.copy()
        self.question_font.configure(size=base.cget("size") + 4, weight="bold")
        self.bold_font = base.copy()
        self.bold_font.configure(weight="bold")

        header = ttk.Frame(self, padding=(16, 10))
        header.pack(fill="x")
        self.section_label = ttk.Label(header, font=self.bold_font)
        self.section_label.pack(side="left")
        for code in ("en", "pl"):
            ttk.Radiobutton(
                header, text=self.texts.ui(f"lang_{code}"), value=code,
                variable=self.lang, command=self.change_language,
            ).pack(side="right", padx=4)

        ttk.Separator(self).pack(fill="x")
        self.body = ttk.Frame(self, padding=(24, 16))
        self.body.pack(fill="both", expand=True)
        ttk.Separator(self).pack(fill="x")
        footer = ttk.Frame(self, padding=(16, 10))
        footer.pack(fill="x")
        self.back_button = ttk.Button(footer, command=self.go_back)
        self.back_button.pack(side="left")
        self.restart_button = ttk.Button(footer, command=self.restart)
        self.restart_button.pack(side="left", padx=8)
        self.next_button = ttk.Button(footer, command=self.next_question)
        self.next_button.pack(side="right")
        self.message = ttk.Label(footer, foreground="#b00020")
        self.message.pack(side="right", padx=12)
        self.render()

    def render(self):
        self.texts = Texts(self.lang.get())
        self.title(self.texts.ui("title"))
        self.back_button.configure(
            text=self.texts.ui("back"),
            state="normal" if self.dialog.history else "disabled",
        )
        self.restart_button.configure(text=self.texts.ui("restart"))
        self.next_button.configure(text=self.texts.ui("next"))
        self.message.configure(text="")
        for widget in self.body.winfo_children():
            widget.destroy()

        question = self.dialog.current()
        if question is None:
            self.section_label.configure(text="")
            self.next_button.pack_forget()
            self.show_results()
        else:
            if not self.next_button.winfo_ismapped():
                self.next_button.pack(side="right", before=self.message)
            self.show_question(question)

    def show_question(self, question):
        question_id, section, choice, _, _ = question
        text, options = self.texts.question(question_id)
        self.section_label.configure(
            text=f"{self.texts.ui('section')}: {self.texts.section(section)}"
            f"   |   {self.texts.ui('question_n', n=self.dialog.question_number)}"
        )
        ttk.Label(
            self.body, text=text, font=self.question_font,
            wraplength=760, justify="left",
        ).pack(anchor="w", pady=(0, 6))
        ttk.Label(
            self.body,
            text=self.texts.ui("pick_many" if choice == "multiple" else "pick_one"),
            foreground="#555555",
        ).pack(anchor="w", pady=(0, 14))

        self.multi_vars = {}
        self.single_var = tk.StringVar(value="")
        self.options = [value for value, _ in options]
        for value, label in options:
            if choice == "multiple":
                variable = tk.BooleanVar(value=False)
                self.multi_vars[value] = variable
                ttk.Checkbutton(
                    self.body, text=label, variable=variable,
                ).pack(anchor="w", pady=4)
            else:
                ttk.Radiobutton(
                    self.body, text=label, value=value,
                    variable=self.single_var,
                ).pack(anchor="w", pady=4)
        self.choice = choice

    def show_results(self):
        ttk.Label(
            self.body, text=self.texts.ui("results_title"),
            font=self.question_font,
        ).pack(anchor="w", pady=(0, 8))
        canvas = tk.Canvas(self.body, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.body, orient="vertical", command=canvas.yview)
        area = ttk.Frame(canvas)
        area.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        window = canvas.create_window((0, 0), window=area, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window, width=event.width),
        )
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        groups = self.dialog.recommendations()
        if not groups:
            ttk.Label(area, text=self.texts.ui("no_results")).pack(anchor="w")
        for section, channels in groups:
            ttk.Label(
                area, text=self.texts.section(section), font=self.bold_font,
            ).pack(anchor="w", pady=(10, 2))
            for channel in channels:
                info = self.texts.channel(channel)
                ttk.Label(
                    area, text=info["name"], font=self.bold_font,
                ).pack(anchor="w", pady=3)
                if info["note"]:
                    ttk.Label(
                        area, text=info["note"], wraplength=720,
                        foreground="#555555",
                    ).pack(anchor="w", padx=12)

        ttk.Label(
            area, text=self.texts.ui("your_answers"), font=self.bold_font,
        ).pack(anchor="w", pady=(18, 2))
        for question_id, values in self.dialog.history:
            text, _ = self.texts.question(question_id)
            options = self.texts.data["questions"][question_id]["options"]
            labels = ", ".join(options[value] for value in values)
            ttk.Label(
                area,
                text=f"{text}  {self.texts.ui('arrow')}  {labels}",
                wraplength=720,
                justify="left",
            ).pack(anchor="w", padx=12, pady=1)

    def next_question(self):
        if self.choice == "multiple":
            values = [value for value in self.options if self.multi_vars[value].get()]
        else:
            values = [self.single_var.get()] if self.single_var.get() else []
        if not values:
            self.message.configure(text=self.texts.ui("need_choice"))
            return
        self.dialog.answer(values)
        self.render()

    def go_back(self):
        self.dialog.back()
        self.render()

    def restart(self):
        self.dialog.restart()
        self.render()

    def change_language(self):
        self.render()


def run_console(dialog, texts):
    while (question := dialog.current()) is not None:
        question_id, section, choice, _, _ = question
        text, options = texts.question(question_id)
        print(f"\n[{texts.section(section)}] {texts.ui('question_n', n=dialog.question_number)}")
        print(text)
        for number, (_, label) in enumerate(options, 1):
            print(f"  {number}) {label}")
        print(texts.ui("pick_many" if choice == "multiple" else "pick_one"))
        try:
            answer = input("> ").strip()
            values = [options[int(part) - 1][0] for part in answer.split(",") if part]
            dialog.answer(values)
        except (ValueError, IndexError):
            print(texts.ui("need_choice"))

    print(f"\n{texts.ui('results_title')}")
    for section, channels in dialog.recommendations():
        print(f"- {texts.section(section)}")
        for channel in channels:
            info = texts.channel(channel)
            print(f"    * {info['name']}" + (f" - {info['note']}" if info["note"] else ""))
