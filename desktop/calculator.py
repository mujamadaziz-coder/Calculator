"""Calculator for Windows. Uses only Python's standard library."""
import os
import re
import shutil
import tempfile
import threading
import uuid
from decimal import Decimal, localcontext
from pathlib import Path
from queue import Queue, Empty
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

BG, PANEL, GOLD, WHITE, MUTED = '#12151c', '#222834', '#ffad42', '#ffffff', '#a5afc1'
VIDEOS = {'.mp4', '.mkv', '.avi', '.mov', '.webm', '.m4v', '.wmv'}


def calculate(expression):
    tokens = re.findall(r'\d+(?:\.\d*)?|\.\d+|[+\-×÷%]', expression)
    if ''.join(tokens) != expression or not tokens:
        raise ValueError('Invalid expression')
    position = 0

    def number():
        nonlocal position
        negative = position < len(tokens) and tokens[position] == '-'
        if negative:
            position += 1
        if position >= len(tokens):
            raise ValueError('Missing number')
        value = Decimal(tokens[position])
        position += 1
        if position < len(tokens) and tokens[position] == '%':
            value /= 100
            position += 1
        return -value if negative else value

    def term():
        nonlocal position
        value = number()
        while position < len(tokens) and tokens[position] in ('×', '÷'):
            op = tokens[position]
            position += 1
            right = number()
            value = value * right if op == '×' else value / right
        return value

    with localcontext() as context:
        context.prec = 28
        value = term()
        while position < len(tokens) and tokens[position] in ('+', '-'):
            op = tokens[position]
            position += 1
            right = term()
            value = value + right if op == '+' else value - right
        if position != len(tokens) or not value.is_finite():
            raise ValueError('Invalid expression')
        result = format(value, 'f')
        return result.rstrip('0').rstrip('.') if '.' in result else result


def import_file(source, vault):
    """Commit a complete streamed copy; never expose a partial file in the list."""
    source = Path(source)
    folder = vault / str(uuid.uuid4())
    folder.mkdir(parents=True)
    temporary = folder / '.importing'
    try:
        shutil.copyfile(source, temporary)
        temporary.replace(folder / source.name)
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def size_text(size):
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if size < 1024 or unit == 'TB':
            return f'{size:.1f} {unit}'
        size /= 1024


class Calculator(tk.Tk):
    def __init__(self, storage=None):
        super().__init__()
        self.title('Calculator')
        self.geometry('430x640')
        self.minsize(380, 540)
        self.configure(bg=BG)
        import sys
        icon = Path(getattr(sys, '_MEIPASS', Path(__file__).parent)) / 'calculator.ico'
        if icon.exists():
            self.iconbitmap(str(icon))
        self.storage = Path(storage) if storage else Path(os.getenv('LOCALAPPDATA', Path.home())) / 'Calculator' / 'vault'
        self.storage.mkdir(parents=True, exist_ok=True)
        self.expression = ''
        self.answered = False
        self.unlocked = False
        self.busy = False
        self.events = Queue()
        self.filter = 'Barchasi'
        self.bind('<Key>', self.keyboard)
        self.bind('<Unmap>', self.minimized)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.show_calculator()
        self.after(150, self.process_events)

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def label(self, parent, text, size=14, color=WHITE):
        return tk.Label(parent, text=text, bg=BG, fg=color, font=('Segoe UI', size))

    def button(self, parent, text, command, accent=False):
        return tk.Button(parent, text=text, command=command, bg=GOLD if accent else PANEL,
                         fg=BG if accent else WHITE, activebackground=GOLD, activeforeground=BG,
                         relief='flat', bd=0, font=('Segoe UI', 16), cursor='hand2', padx=10, pady=12)

    def show_calculator(self):
        self.clear()
        self.label(self, 'Calculator', 23).pack(anchor='w', padx=24, pady=20)
        self.display = tk.StringVar(value=self.expression or '0')
        self.screen = self.label(self, '', 36)
        self.screen.configure(textvariable=self.display, anchor='e', wraplength=380)
        self.screen.pack(fill='both', expand=True, padx=24, pady=16)
        keys = tk.Frame(self, bg=BG)
        keys.pack(fill='both', expand=True, padx=16, pady=(0, 16))
        for r, row in enumerate([['AC', '⌫', '%', '÷'], ['7', '8', '9', '×'], ['4', '5', '6', '−'], ['1', '2', '3', '+'], ['00', '0', '.', '=']]):
            keys.rowconfigure(r, weight=1)
            for c, key in enumerate(row):
                keys.columnconfigure(c, weight=1, uniform='key')
                self.button(keys, key, lambda k=key: self.key(k), key in ('÷', '×', '−', '+', '=')).grid(row=r, column=c, sticky='nsew', padx=4, pady=4)

    def keyboard(self, event):
        if self.unlocked:
            if event.keysym == 'Escape':
                self.lock()
            return
        mapping = {'Return': '=', 'KP_Enter': '=', 'BackSpace': '⌫', 'Escape': 'AC', 'Delete': 'AC'}
        key = mapping.get(event.keysym, event.char)
        key = {'*': '×', '/': '÷', '-': '−'}.get(key, key)
        if key and (key in '0123456789.%+×÷−=' or key in ('AC', '⌫')):
            self.key(key)
            return 'break'

    def key(self, key):
        if key == 'AC':
            self.expression = ''
            self.answered = False
        elif key == '⌫':
            self.expression = self.expression[:-1]
            self.answered = False
        elif key == '=':
            try:
                self.expression = calculate(self.expression)
                self.answered = True
            except Exception:
                messagebox.showerror('Calculator', 'Hisobni tekshiring. Nolga bo‘lish mumkin emas.', parent=self)
        else:
            key = '-' if key == '−' else key
            if self.answered and (key.isdigit() or key == '.'):
                self.expression = ''
            self.answered = False
            if len(self.expression) >= 100:
                return
            if key in '+×÷' and not self.expression:
                return
            if key in '+-×÷' and self.expression and self.expression[-1] in '+-×÷':
                self.expression = self.expression[:-1]
            self.expression += key
        if self.expression == '1677':
            self.expression = ''
            self.unlocked = True
            self.show_vault()
        else:
            self.display.set(self.expression or '0')
            self.screen.configure(font=('Segoe UI', 36 if len(self.expression) < 16 else 19))

    def lock(self):
        self.unlocked = False
        self.expression = ''
        self.show_calculator()

    def minimized(self, event):
        if event.widget is self and self.state() == 'iconic' and self.unlocked:
            self.lock()

    def show_vault(self):
        self.clear()
        header = tk.Frame(self, bg=BG)
        header.pack(fill='x', padx=18, pady=16)
        self.label(header, 'Maxfiy fayllar', 22).pack(side='left')
        self.button(header, 'Yopish', self.lock).pack(side='right')
        all_files = sorted((p for p in self.storage.glob('*/*') if p.is_file() and p.name != '.importing'), key=lambda p: p.stat().st_mtime, reverse=True)
        self.label(self, f'{len(all_files)} ta fayl · {size_text(sum(p.stat().st_size for p in all_files))}', 11, MUTED).pack(anchor='w', padx=22)
        tabs = tk.Frame(self, bg=BG)
        tabs.pack(fill='x', padx=18, pady=14)
        for name in ('Barchasi', 'Videolar', 'O‘yin/fayl'):
            self.button(tabs, name, lambda n=name: self.change_filter(n), self.filter == name).pack(side='left', fill='x', expand=True, padx=2)
        self.visible = [p for p in all_files if self.filter == 'Barchasi' or (p.suffix.lower() in VIDEOS) == (self.filter == 'Videolar')]
        frame = tk.Frame(self, bg=PANEL)
        frame.pack(fill='both', expand=True, padx=20)
        self.list = tk.Listbox(frame, bg=PANEL, fg=WHITE, selectbackground=GOLD, selectforeground=BG,
                               font=('Segoe UI', 12), relief='flat', highlightthickness=0, activestyle='none')
        scroll = ttk.Scrollbar(frame, command=self.list.yview)
        scroll.pack(side='right', fill='y')
        self.list.configure(yscrollcommand=scroll.set)
        self.list.pack(fill='both', expand=True)
        for p in self.visible:
            self.list.insert('end', f'{p.name}   ·   {size_text(p.stat().st_size)}')
        self.list.bind('<Double-Button-1>', lambda event: self.open_video())
        actions = tk.Frame(self, bg=BG)
        actions.pack(fill='x', padx=18, pady=10)
        for label, command in [('Ochish', self.open_video), ('Eksport', self.export), ('O‘chirish', self.delete)]:
            self.button(actions, label, command).pack(side='left', fill='x', expand=True, padx=2)
        self.label(self, 'Nusxalanmoqda…' if self.busy else 'Desktop / Downloads’dan fayl tanlang', 11, MUTED).pack(pady=4)
        add = self.button(self, '+   Fayl qo‘shish', self.pick, True)
        add.pack(fill='x', padx=20, pady=(5, 18))
        if self.busy:
            add.configure(state='disabled')

    def change_filter(self, name):
        self.filter = name
        self.show_vault()

    def selected(self):
        selected = self.list.curselection()
        if not selected:
            messagebox.showinfo('Calculator', 'Avval faylni tanlang.', parent=self)
            return None
        return self.visible[selected[0]]

    def open_video(self):
        path = self.selected()
        if not path:
            return
        if path.suffix.lower() not in VIDEOS:
            messagebox.showinfo('Fayl', 'O‘yin yoki boshqa faylni eksport qilib, mos dasturda oching.', parent=self)
            return
        try:
            os.startfile(str(path))
            self.lock()
        except OSError as exc:
            messagebox.showerror('Video', f'Video pleyerda ochilmadi: {exc}', parent=self)

    def pick(self):
        paths = filedialog.askopenfilenames(parent=self, title='Video yoki o‘yin fayllarini qo‘shish', initialdir=Path.home() / 'Downloads', filetypes=[('Barcha fayllar', '*.*')])
        if not paths:
            return
        self.busy = True
        self.show_vault()

        def worker():
            success = 0
            for path in paths:
                try:
                    import_file(path, self.storage)
                    success += 1
                except OSError:
                    pass
            self.events.put(f'{success}/{len(paths)} ta fayl saqlandi.' + (' Xotira yoki fayl ruxsatini tekshiring.' if success < len(paths) else ''))
        threading.Thread(target=worker, daemon=True).start()

    def export(self):
        path = self.selected()
        if not path or self.busy:
            return
        destination = filedialog.asksaveasfilename(parent=self, title='Faylni eksport qilish', initialfile=path.name, initialdir=Path.home() / 'Downloads')
        if not destination:
            return
        target = Path(destination)
        if target.resolve() == path.resolve():
            return
        self.busy = True
        self.show_vault()

        def worker():
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
                    temporary = Path(f.name)
                shutil.copyfile(path, temporary)
                temporary.replace(target)
                self.events.put('Fayl eksport qilindi.')
            except OSError:
                self.events.put('Eksport bajarilmadi. Xotira va ruxsatlarni tekshiring.')
            finally:
                if temporary:
                    temporary.unlink(missing_ok=True)
        threading.Thread(target=worker, daemon=True).start()

    def delete(self):
        path = self.selected()
        if not path or self.busy:
            return
        if messagebox.askyesno('O‘chirish', f'{path.name}\n\nFayl o‘chirilsinmi?', parent=self):
            try:
                path.unlink()
                path.parent.rmdir()
                self.show_vault()
            except OSError as exc:
                messagebox.showerror('Xato', str(exc), parent=self)

    def process_events(self):
        try:
            message = self.events.get_nowait()
        except Empty:
            pass
        else:
            self.busy = False
            if self.unlocked:
                self.show_vault()
                messagebox.showinfo('Calculator', message, parent=self)
        self.after(150, self.process_events)

    def close(self):
        if self.busy:
            messagebox.showinfo('Calculator', 'Nusxalash tugashini kuting.', parent=self)
        else:
            self.destroy()


if __name__ == '__main__':
    Calculator().mainloop()
