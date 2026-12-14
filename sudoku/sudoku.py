import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import copy

# Базовая решенная сетка Судоку 9x9
BASE_SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9]
]

class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Головоломка Судоку")
        self.root.geometry("550x620")
        self.root.resizable(True, True)

        # Состояние игры
        self.solution = copy.deepcopy(BASE_SOLUTION)
        self.puzzle = copy.deepcopy(BASE_SOLUTION)
        self.cells = {}
        self.font_size = 18
        self.cell_size = 50
        self.entries = []

        self.create_menu()
        self.create_widgets()
        self.new_game(difficulty="Средний")

    def create_menu(self):
        """Создание верхнего меню приложения"""
        menubar = tk.Menu(self.root)

        # Меню "Игра"
        game_menu = tk.Menu(menubar, tearoff=0)
        game_menu.add_command(label="Новая игра (Легкий)", command=lambda: self.new_game("Легкий"))
        game_menu.add_command(label="Новая игра (Средний)", command=lambda: self.new_game("Средний"))
        game_menu.add_command(label="Новая игра (Сложный)", command=lambda: self.new_game("Сложный"))
        game_menu.add_separator()
        game_menu.add_command(label="Проверить решение", command=self.check_solution)
        game_menu.add_command(label="Показать ответ", command=self.reveal_solution)
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Игра", menu=game_menu)

        # Меню "Настройки" (настройка размеров окна и шрифта)
        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(label="Изменить размер окна...", command=self.change_window_size)
        settings_menu.add_command(label="Увеличить шрифт", command=lambda: self.change_font(2))
        settings_menu.add_command(label="Уменьшить шрифт", command=lambda: self.change_font(-2))
        menubar.add_cascade(label="Настройки", menu=settings_menu)

        # Меню "Справка"
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Правила игры", command=self.show_rules)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)

    def create_widgets(self):
        """Создание основного интерфейса"""
        self.main_frame = tk.Frame(self.root, padx=10, pady=10)
        self.main_frame.pack(expand=True, fill="both")

        # Статусная строка
        self.status_label = tk.Label(
            self.main_frame, 
            text="Выберите уровень сложности в меню «Игра»", 
            font=("Arial", 12, "bold"),
            fg="#333333"
        )
        self.status_label.pack(pady=(0, 10))

        # Контейнер для сетки 9x9
        self.grid_frame = tk.Frame(self.main_frame, bg="#2c3e50", bd=3, relief=tk.SOLID)
        self.grid_frame.pack(pady=5)

        # Панель кнопок внизу
        btn_frame = tk.Frame(self.main_frame, pady=10)
        btn_frame.pack(fill="x", side="bottom")

        tk.Button(btn_frame, text="Проверить", font=("Arial", 11), bg="#2ecc71", fg="white",
                  command=self.check_solution).pack(side="left", padx=5, expand=True, fill="x")
        tk.Button(btn_frame, text="Очистить всё", font=("Arial", 11), bg="#e67e22", fg="white",
                  command=self.clear_user_inputs).pack(side="left", padx=5, expand=True, fill="x")
        tk.Button(btn_frame, text="Новая игра", font=("Arial", 11), bg="#3498db", fg="white",
                  command=lambda: self.new_game("Средний")).pack(side="left", padx=5, expand=True, fill="x")

        # Валидация ввода (разрешаем только цифры 1-9, пустую строку и блокируем ввод букв)
        vcmd = (self.root.register(self.validate_input), '%P')

        for r in range(9):
            for c in range(9):
                # Визуальное разделение блоков 3x3 с помощью разных цветов рамок
                bg_color = "#ecf0f1" if (r // 3 + c // 3) % 2 == 0 else "#dfe6e9"
                entry = tk.Entry(
                    self.grid_frame,
                    width=3,
                    font=("Arial", self.font_size, "bold"),
                    justify="center",
                    bg=bg_color,
                    fg="#2c3e50",
                    relief=tk.RIDGE,
                    bd=2 if r % 3 == 0 else 1,
                    validate="key",
                    validatecommand=vcmd
                )
                entry.grid(row=r, column=c, padx=1, pady=1, ipady=8)
                entry.bind("<KeyRelease>", lambda event, row=r, col=c: self.highlight_errors(row, col))
                self.cells[(r, c)] = entry
                self.entries.append(entry)

    def validate_input(self, new_value):
        """Обработка исключений/валидация ввода: только цифры 1-9 или пустая строка"""
        if new_value == "":
            return True
        if len(new_value) > 1:
            return False
        if new_value.isdigit() and new_value != "0":
            return True
        # Если ввели букву или спецсимвол, уведомляем и отклоняем ввод
        self.status_label.config(text="Ошибка ввода: вводите только цифры от 1 до 9!", fg="#e74c3c")
        return False

    def new_game(self, difficulty="Средний"):
        """Генерация новой головоломки в зависимости от сложности"""
        try:
            # Количество пустых клеток в зависимости от сложности
            empty_cells = {"Легкий": 35, "Средний": 45, "Сложный": 55}.get(difficulty, 45)
            
            self.puzzle = copy.deepcopy(BASE_SOLUTION)
            coords = [(r, c) for r in range(9) for c in range(9)]
            random.shuffle(coords)

            for r, c in coords[:empty_cells]:
                self.puzzle[r][c] = 0

            # Отрисовка на поле
            for r in range(9):
                for c in range(9):
                    cell = self.cells[(r, c)]
                    cell.config(state=tk.NORMAL, fg="#2c3e50", bg="#ecf0f1" if (r//3 + c//3) % 2 == 0 else "#dfe6e9")
                    cell.delete(0, tk.END)
                    
                    if self.puzzle[r][c] != 0:
                        cell.insert(0, str(self.puzzle[r][c]))
                        # Неизменяемые клетки делаем серо-голубыми
                        cell.config(state="readonly", readonlybackground="#bdc3c7", fg="#000000")
                    else:
                        cell.config(bg="white")

            self.status_label.config(text=f"Новая игра ({difficulty}). Удачи!", fg="#2980b9")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать игру: {e}")

    def highlight_errors(self, row, col):
        """Подсветка конфликтов в строке/столбце/квадрате в реальном времени"""
        try:
            cell = self.cells[(row, col)]
            val = cell.get()
            if not val or self.puzzle[row][col] != 0:
                return

            # Проверка на дубликаты в строке, столбце и секторе 3x3
            conflict = False
            for i in range(9):
                if i != col and self.cells[(row, i)].get() == val:
                    conflict = True
                if i != row and self.cells[(i, col)].get() == val:
                    conflict = True

            start_r, start_c = (row // 3) * 3, (col // 3) * 3
            for r in range(start_r, start_r + 3):
                for c in range(start_c, start_c + 3):
                    if (r, c) != (row, col) and self.cells[(r, c)].get() == val:
                        conflict = True

            if conflict:
                cell.config(fg="#e74c3c")  # Красный цвет при конфликте
                self.status_label.config(text="Внимание: обнаружено совпадение цифр!", fg="#e74c3c")
            else:
                cell.config(fg="#2980b9")  # Синий цвет для корректного ввода
                self.status_label.config(text="Игра продолжается...", fg="#333333")
        except Exception:
            pass  # Игнорируем промежуточные состояния при стирании

    def check_solution(self):
        """Проверка правильности заполнения всей сетки"""
        try:
            for r in range(9):
                for c in range(9):
                    val = self.cells[(r, c)].get()
                    if not val:
                        messagebox.showwarning("Не завершено", "Заполните все пустые клетки перед проверкой!")
                        return
                    if int(val) != self.solution[r][c]:
                        messagebox.showinfo("Результат", f"Найдена ошибка в строке {r+1}, столбце {c+1}.")
                        self.cells[(r, c)].config(fg="#e74c3c")
                        return

            messagebox.showinfo("Победа!", "Поздравляем! Судоку решено абсолютно верно!")
            self.status_label.config(text="Победа! Головоломка решена!", fg="#27ae60")
        except ValueError:
            messagebox.showerror("Ошибка данных", "Обнаружены некорректные символы.")
        except Exception as e:
            messagebox.showerror("Непредвиденная ошибка", str(e))

    def reveal_solution(self):
        """Открывает правильный ответ на поле"""
        if messagebox.askyesno("Подсказка", "Вы уверены, что хотите увидеть правильное решение?"):
            try:
                for r in range(9):
                    for c in range(9):
                        cell = self.cells[(r, c)]
                        cell.config(state=tk.NORMAL)
                        cell.delete(0, tk.END)
                        cell.insert(0, str(self.solution[r][c]))
                        cell.config(fg="#27ae60")
                        if self.puzzle[r][c] != 0:
                            cell.config(state="readonly")
                self.status_label.config(text="Показано правильное решение.", fg="#27ae60")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def clear_user_inputs(self):
        """Очищает только те клетки, которые вводил пользователь"""
        try:
            for r in range(9):
                for c in range(9):
                    if self.puzzle[r][c] == 0:
                        cell = self.cells[(r, c)]
                        cell.config(state=tk.NORMAL, fg="#2c3e50")
                        cell.delete(0, tk.END)
            self.status_label.config(text="Пользовательский ввод очищен.", fg="#333333")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def change_window_size(self):
        """Настройка размеров окна через диалоговое окно (с обработкой ошибок)"""
        try:
            width = simpledialog.askinteger("Размер окна", "Введите ширину окна (от 450 до 1000):", 
                                            minvalue=450, maxvalue=1000, initialvalue=self.root.winfo_width())
            if width:
                height = simpledialog.askinteger("Размер окна", "Введите высоту окна (от 550 до 1000):", 
                                                 minvalue=550, maxvalue=1000, initialvalue=self.root.winfo_height())
                if height:
                    self.root.geometry(f"{width}x{height}")
        except Exception as e:
            messagebox.showerror("Ошибка размера", f"Некорректный размер окна: {e}")

    def change_font(self, delta):
        """Изменение размера шрифта цифр"""
        self.font_size = max(10, min(28, self.font_size + delta))
        for entry in self.entries:
            entry.config(font=("Arial", self.font_size, "bold"))

    def show_rules(self):
        rules = (
            "Правила Судоку:\n\n"
            "1. Игровое поле состоит из квадрата 9x9.\n"
            "2. Каждая строка должна содержать цифры от 1 до 9 без повторений.\n"
            "3. Каждый столбец должен содержать цифры от 1 до 9 без повторений.\n"
            "4. Каждый малый квадрат 3x3 должен содержать цифры от 1 до 9 без повторений.\n\n"
            "Ошибочные дубликаты подсвечиваются красным цветом автоматически."
        )
        messagebox.showinfo("Правила игры", rules)

    def show_about(self):
        messagebox.showinfo("О программе", "Лабораторная работа №3\nПриложение с графическим интерфейсом: «Судоку»\nВыполнено на Python + Tkinter")

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = SudokuApp(root)
        root.mainloop()
    except Exception as fatal_error:
        # Глобальный перехват критических ошибок
        print(f"Критическая ошибка при запуске: {fatal_error}")