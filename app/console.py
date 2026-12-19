"""Prosty tryb tekstowy (ten sam dialog bez okna) - do demonstracji i testow recznych."""
from .dialog import Dialog
from .texts import Texts


def run_console(dialog: Dialog, texts: Texts, read=input, write=print) -> None:
    while True:
        question = dialog.current()
        if question is None:
            break
        text, options = texts.question(question.id)
        write(f"\n[{texts.section(question.section)}] {texts.ui('question_n', n=dialog.question_number)}")
        write(text)
        for number, (_, label) in enumerate(options, 1):
            write(f"  {number}) {label}")
        write(texts.ui('pick_many' if question.choice == 'multiple' else 'pick_one'))
        raw = read("> ").strip()
        try:
            picked = [options[int(part) - 1][0] for part in raw.replace(" ", "").split(",") if part]
            dialog.answer(picked)
        except (ValueError, IndexError):
            write(texts.ui('need_choice'))
    write("\n" + texts.ui('results_title'))
    groups = dialog.recommendations()
    if not groups:
        write(texts.ui('no_results'))
    for section, recs in groups:
        write(f"- {texts.section(section)}")
        for rec in recs:
            info = texts.channel(rec.channel)
            write(f"    * {info['name']}" + (f" - {info['note']}" if info['note'] else ""))
