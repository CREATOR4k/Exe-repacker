import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import os

class ExeConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python to EXE Конвертер")
        self.root.geometry("500x320")
        self.root.resizable(False, False)

        # Переменные для хранения путей и настроек
        self.script_path = tk.StringVar()
        self.icon_path = tk.StringVar()
        self.onefile = tk.BooleanVar(value=True)
        self.noconsole = tk.BooleanVar(value=False)

        self.create_widgets()

    def create_widgets(self):
        # Выбор файла .py
        tk.Label(self.root, text="1. Выберите Python файл (.py):", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        frame_script = tk.Frame(self.root)
        frame_script.pack(fill="x", padx=20)
        tk.Entry(frame_script, textvariable=self.script_path, width=48, state="readonly").pack(side="left", padx=(0, 10))
        tk.Button(frame_script, text="Обзор...", command=self.browse_script).pack(side="left")

        # Выбор иконки .ico (необязательно)
        tk.Label(self.root, text="2. Выберите иконку (.ico) — необязательно:", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        frame_icon = tk.Frame(self.root)
        frame_icon.pack(fill="x", padx=20)
        tk.Entry(frame_icon, textvariable=self.icon_path, width=48, state="readonly").pack(side="left", padx=(0, 10))
        tk.Button(frame_icon, text="Обзор...", command=self.browse_icon).pack(side="left")

        # Настройки сборки
        tk.Label(self.root, text="3. Настройки сборки:", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        tk.Checkbutton(self.root, text="Собрать в один файл (--onefile)", variable=self.onefile).pack(anchor="w", padx=20)
        tk.Checkbutton(self.root, text="Скрыть окно консоли (--noconsole, для GUI программ)", variable=self.noconsole).pack(anchor="w", padx=20)

        # Кнопка запуска и статус
        self.btn_convert = tk.Button(self.root, text="Конвертировать в EXE", bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), command=self.start_conversion)
        self.btn_convert.pack(pady=(20, 5), ipadx=10, ipady=5)

        self.status_label = tk.Label(self.root, text="Готов к работе", fg="gray")
        self.status_label.pack()

    def browse_script(self):
        file = filedialog.askopenfilename(filetypes=[("Python файлы", "*.py")])
        if file:
            self.script_path.set(file)

    def browse_icon(self):
        file = filedialog.askopenfilename(filetypes=[("Иконки", "*.ico")])
        if file:
            self.icon_path.set(file)

    def start_conversion(self):
        if not self.script_path.get():
            messagebox.showwarning("Ошибка", "Пожалуйста, выберите .py файл!")
            return

        # Блокируем кнопку на время сборки
        self.btn_convert.config(state="disabled")
        self.status_label.config(text="Идет компиляция... Пожалуйста, подождите.", fg="blue")
        
        # Запускаем в отдельном потоке, чтобы окно не зависло
        threading.Thread(target=self.run_pyinstaller, daemon=True).start()

    def run_pyinstaller(self):
        script = self.script_path.get()
        output_dir = os.path.dirname(script)
        
        # Формируем команду для PyInstaller
        cmd = ["pyinstaller", "--distpath", os.path.join(output_dir, "dist")]
        
        if self.onefile.get():
            cmd.append("--onefile")
        if self.noconsole.get():
            cmd.append("--noconsole")
        if self.icon_path.get():
            cmd.extend(["--icon", self.icon_path.get()])
            
        cmd.append(script)

        try:
            # Запуск процесса без открытия лишнего окна консоли
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            process = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, startupinfo=startupinfo)
            
            if process.returncode == 0:
                self.root.after(0, lambda: self.on_success(output_dir))
            else:
                self.root.after(0, lambda: self.on_error(process.stderr))
        except Exception as e:
            self.root.after(0, lambda: self.on_error(str(e)))

    def on_success(self, output_dir):
        self.btn_convert.config(state="normal")
        self.status_label.config(text="Готово! Файл сохранен в папке dist.", fg="green")
        messagebox.showinfo("Успех", f"Конвертация завершена!\nИщите .exe файл в папке:\n{os.path.join(output_dir, 'dist')}")

    def on_error(self, error_msg):
        self.btn_convert.config(state="normal")
        self.status_label.config(text="Ошибка при компиляции.", fg="red")
        messagebox.showerror("Ошибка", f"Произошла ошибка:\n{error_msg[-500:]}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExeConverterApp(root)
    root.mainloop()
