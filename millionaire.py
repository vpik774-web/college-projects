import tkinter as tk
from tkinter import messagebox
import random

QUESTION_POOL = [
    {"q": "Столица России?",
     "opts": ["Санкт-Петербург", "Москва", "Казань", "Новосибирск"], "a": 1},
    {"q": "Сколько планет в Солнечной системе?",
     "opts": ["7", "8", "9", "10"], "a": 1},
    {"q": "Какой химический символ у золота?",
     "opts": ["Go", "Gd", "Au", "Ag"], "a": 2},
    {"q": "Кто написал «Войну и мир»?",
     "opts": ["Достоевский", "Толстой", "Чехов", "Пушкин"], "a": 1},
    {"q": "Сколько минут в одном часе?",
     "opts": ["30", "60", "90", "100"], "a": 1},
    {"q": "Какой океан самый большой?",
     "opts": ["Атлантический", "Индийский", "Тихий", "Северный Ледовитый"], "a": 2},
    {"q": "В каком году человек впервые полетел в космос?",
     "opts": ["1957", "1961", "1965", "1969"], "a": 1},
    {"q": "Сколько цветов в радуге?",
     "opts": ["5", "6", "7", "8"], "a": 2},
    {"q": "Какой язык программирования создал Гвидо ван Россум?",
     "opts": ["Java", "C++", "Python", "Ruby"], "a": 2},
    {"q": "Столица Франции?",
     "opts": ["Лондон", "Берлин", "Мадрид", "Париж"], "a": 3},
    {"q": "Сколько байт в одном килобайте?",
     "opts": ["100", "1000", "1024", "2048"], "a": 2},
    {"q": "Кто написал симфонию № 5 («та-та-та-таам»)?",
     "opts": ["Моцарт", "Бетховен", "Бах", "Шопен"], "a": 1},
    {"q": "Какая самая длинная река в мире?",
     "opts": ["Амазонка", "Нил", "Миссисипи", "Янцзы"], "a": 1},
    {"q": "Сколько костей в теле взрослого человека?",
     "opts": ["106", "206", "306", "406"], "a": 1},
    {"q": "Результат выражения 2 ** 10 в Python?",
     "opts": ["20", "100", "1024", "2048"], "a": 2},
    {"q": "Кто написал «Преступление и наказание»?",
     "opts": ["Толстой", "Достоевский", "Гоголь", "Чехов"], "a": 1},
    {"q": "Самая маленькая страна в мире?",
     "opts": ["Монако", "Ватикан", "Сан-Марино", "Лихтенштейн"], "a": 1},
    {"q": "В каком году началась Вторая мировая война?",
     "opts": ["1914", "1939", "1941", "1945"], "a": 1},
    {"q": "Сколько струн у классической гитары?",
     "opts": ["4", "5", "6", "7"], "a": 2},
    {"q": "Какой газ составляет большую часть атмосферы Земли?",
     "opts": ["Кислород", "Углекислый газ", "Азот", "Водород"], "a": 2},
    {"q": "Кто изобрёл лампочку накаливания?",
     "opts": ["Тесла", "Эдисон", "Ньютон", "Эйнштейн"], "a": 1},
    {"q": "Сколько континентов на Земле?",
     "opts": ["5", "6", "7", "8"], "a": 2},
    {"q": "Какая планета самая большая в Солнечной системе?",
     "opts": ["Сатурн", "Юпитер", "Нептун", "Уран"], "a": 1},
    {"q": "В каком городе находится Эйфелева башня?",
     "opts": ["Лондон", "Рим", "Париж", "Берлин"], "a": 2},
    {"q": "Сколько секунд в минуте?",
     "opts": ["30", "60", "90", "100"], "a": 1},
]

# Лесенка выигрышей 
PRIZES = [
    100, 200, 300, 500, 1_000,
    2_000, 4_000, 8_000, 16_000, 32_000,
    64_000, 125_000, 250_000, 500_000, 1_000_000
]
SAFE_LEVELS = {4, 9, 14} 
NUM_QUESTIONS = 15


def prepare_questions(pool, count):
    selected = random.sample(pool, count)
    for q in selected:
        # Собираем варианты с меткой правильного
        opts_with_flag = list(enumerate(q["opts"]))
        random.shuffle(opts_with_flag)
        q["opts"] = [text for _, text in opts_with_flag]
        q["a"] = next(i for i, (orig_idx, _) in enumerate(opts_with_flag) if orig_idx == q["a"])
    return selected


class MillionaireApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Кто хочет стать миллионером")
        self.root.geometry("800x550")
        self.root.configure(bg="#0a1a3a")

        # Готовим случайные вопросы при каждом запуске
        self.questions = prepare_questions(QUESTION_POOL, NUM_QUESTIONS)

        self.current_q = 0
        self.current_prize = 0
        self.last_safe_prize = 0

        self._build_ui()
        self._load_question()

    def _build_ui(self):
        title = tk.Label(
            self.root, text="КТО ХОЧЕТ СТАТЬ МИЛЛИОНЕРОМ",
            font=("Arial", 20, "bold"), fg="#ffd700", bg="#0a1a3a"
        )
        title.pack(pady=10)

        self.question_label = tk.Label(
            self.root, text="", font=("Arial", 16, "bold"),
            fg="white", bg="#0a1a3a", wraplength=500
        )
        self.question_label.pack(pady=20)

        self.buttons_frame = tk.Frame(self.root, bg="#0a1a3a")
        self.buttons_frame.pack()

        self.answer_buttons = []
        for i in range(4):
            btn = tk.Button(
                self.buttons_frame, text="", font=("Arial", 12),
                width=25, height=2, bg="#1a3a6a", fg="white",
                activebackground="#2a5a9a", command=lambda idx=i: self._on_answer(idx)
            )
            btn.grid(row=i // 2, column=i % 2, padx=10, pady=5)
            self.answer_buttons.append(btn)

        control_frame = tk.Frame(self.root, bg="#0a1a3a")
        control_frame.pack(pady=10)

        tk.Button(
            control_frame, text="Забрать деньги", font=("Arial", 11),
            bg="#2a7a2a", fg="white", command=self._cash_out
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            control_frame, text="Выход", font=("Arial", 11),
            bg="#7a2a2a", fg="white", command=self._quit
        ).pack(side=tk.LEFT, padx=10)

        self.prize_labels = []
        ladder_frame = tk.Frame(self.root, bg="#0a1a3a")
        ladder_frame.pack(pady=10)

        for i, prize in enumerate(reversed(PRIZES)):
            level = len(PRIZES) - i
            color = "#ffd700" if (len(PRIZES) - 1 - i) in SAFE_LEVELS else "white"
            lbl = tk.Label(
                ladder_frame,
                text=f"{level:2d}  {prize:>10} ₽",
                font=("Arial", 10), fg=color, bg="#0a1a3a", anchor="w", width=18
            )
            lbl.pack()
            self.prize_labels.insert(0, lbl)

    def _load_question(self):
        if self.current_q >= len(self.questions):
            self._game_over(win=True)
            return

        q = self.questions[self.current_q]
        self.question_label.config(text=q["q"])
        for i, btn in enumerate(self.answer_buttons):
            btn.config(text=q["opts"][i], bg="#1a3a6a", state="normal")

        for i, lbl in enumerate(self.prize_labels):
            if i == self.current_q:
                lbl.config(bg="#2a5a9a")
            else:
                lbl.config(bg="#0a1a3a")

    def _on_answer(self, idx):
        q = self.questions[self.current_q]
        for btn in self.answer_buttons:
            btn.config(state="disabled")

        if idx == q["a"]:
            self.answer_buttons[idx].config(bg="green")
            self.current_prize = PRIZES[self.current_q]
            if self.current_q in SAFE_LEVELS:
                self.last_safe_prize = self.current_prize
            self.root.after(1200, self._next_question)
        else:
            self.answer_buttons[idx].config(bg="red")
            self.answer_buttons[q["a"]].config(bg="green")
            self.root.after(1500, lambda: self._game_over(win=False))

    def _next_question(self):
        self.current_q += 1
        self._load_question()

    def _cash_out(self):
        if self.current_q == 0:
            messagebox.showinfo("Забрать деньги", "Вы ещё не ответили ни на один вопрос.")
            return
        prize = PRIZES[self.current_q - 1]
        messagebox.showinfo(
            "Игра окончена",
            f"Вы забрали {prize} ₽ и ушли из игры."
        )
        self.root.quit()

    def _game_over(self, win):
        if win:
            final = PRIZES[-1]
            msg = f"Поздравляем! Вы выиграли главный приз — {final} ₽!"
        else:
            final = self.last_safe_prize
            msg = (f"Неверный ответ! Игра окончена.\n"
                   f"Ваш выигрыш: {final} ₽ (несгораемая сумма).")
        messagebox.showinfo("Результат", msg)
        self.root.quit()

    def _quit(self):
        if messagebox.askyesno("Выход", "Выйти из игры без сохранения выигрыша?"):
            self.root.quit()


if __name__ == "__main__":
    root = tk.Tk()
    app = MillionaireApp(root)
    root.mainloop()