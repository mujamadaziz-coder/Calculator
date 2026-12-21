"""Calculator for Windows. Uses only Python's standard library."""
import os
import re
import shutil
import subprocess
import tempfile
import threading
import uuid
from decimal import Decimal, localcontext
from pathlib import Path
from queue import Queue, Empty
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

BG, PANEL, ACCENT, WHITE, MUTED = '#0c0c0c', '#1a1a1a', '#f5f5f5', '#f5f5f5', '#909090'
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


def append_key(expression, key):
    key = {'−': '-', '*': '×', '/': '÷', ',': '.'}.get(key, key)
    if len(expression) >= 100:
        return expression
    if key.isdigit():
        return expression + ('×' if expression.endswith('%') else '') + key
    if key == '.':
        tail = re.split(r'[+\-×÷]', expression)[-1]
        if '.' in tail or '%' in tail:
            return expression
        return expression + ('0.' if not tail else '.')
    if key == '%':
        return expression + key if expression and expression[-1].isdigit() else expression
    if key in ('+', '-', '×', '÷'):
        if not expression:
            return '-' if key == '-' else ''
        if expression[-1] in '+-×÷':
            if key == '-' and expression[-1] in '×÷':
                return expression + key
            expression = expression.rstrip('+-×÷')
            if not expression:
                return '-' if key == '-' else ''
        return expression + key
    return expression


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
        self.attributes('-fullscreen', True)
        import sys
        icon = Path(getattr(sys, '_MEIPASS', Path(__file__).parent)) / 'calculator.ico'
        if icon.exists():
            self.iconbitmap(str(icon))
        self.storage = Path(storage) if storage else Path(os.getenv('LOCALAPPDATA', Path.home())) / 'Calculator' / 'vault'
        self.storage.mkdir(parents=True, exist_ok=True)
        self.expression = ''
        self.answered = False
        self.last_calculation = ''
        self.unlocked = False
        self.busy = False
        self.events = Queue()
        self.filter = 'Barchasi'
        self.bind('<Key>', self.keyboard)
        self.bind('<Unmap>', self.minimized)
        self.bind('<Configure>', self.resize_content)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.show_calculator()
        self._event_timer = self.after(150, self.process_events)

    def clear(self):
        for child in self.winfo_children():
            child.destroy()
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill='x', padx=24, pady=(12, 0))
        self.label(bar, 'C  /  CALCULATOR', 11, MUTED).pack(side='left')
        self.button(bar, '×  Chiqish', self.close).pack(side='right', padx=(10, 0))
        self.button(bar, '↗  Ekran · F11', self.toggle_fullscreen).pack(side='right')
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill='both', expand=True, padx=24, pady=12)
        self.resize_content()

    def resize_content(self, event=None):
        if event is not None and event.widget is not self:
            return
        if hasattr(self, 'body'):
            width = 1060 if self.unlocked else 620
            self.body.pack_configure(padx=max(20, (self.winfo_width() - width) // 2))
            if not self.unlocked and hasattr(self, 'screen') and self.screen.winfo_exists():
                self.screen.configure(wraplength=max(260, min(width, self.winfo_width() - 80) - 48))

    def toggle_fullscreen(self):
        self.attributes('-fullscreen', not bool(self.attributes('-fullscreen')))

    def label(self, parent, text, size=14, color=WHITE):
        return tk.Label(parent, text=text, bg=BG, fg=color, font=('Segoe UI', size))

    def button(self, parent, text, command, accent=False):
        b = tk.Button(parent, text=text, command=command, bg=ACCENT if accent else PANEL,
                         fg=BG if accent else WHITE, activebackground='#cccccc', activeforeground=BG,
                         relief='flat', bd=0, font=('Segoe UI', 13), cursor='hand2', padx=14, pady=12)
        b.bind('<Enter>', lambda e: b.configure(bg='#dddddd' if accent else '#292929'))
        b.bind('<Leave>', lambda e: b.configure(bg=ACCENT if accent else PANEL))
        return b

    def show_calculator(self):
        self.clear()
        self.label(self.body, 'Calculator', 27).pack(anchor='w', padx=8, pady=(4, 0))
        self.label(self.body, 'Sodda. Aniq. Har kuni.', 11, MUTED).pack(anchor='w', padx=8, pady=(4, 18))
        panel = tk.Frame(self.body, bg=PANEL, highlightbackground='#303030', highlightthickness=1)
        panel.pack(fill='both', expand=True, padx=4, pady=(0, 14))
        self.history = tk.StringVar(value=self.last_calculation)
        tk.Label(panel, textvariable=self.history, bg=PANEL, fg=MUTED, font=('Segoe UI', 12), anchor='e').pack(fill='x', padx=22, pady=(16, 0))
        self.display = tk.StringVar(value=self.expression or '0')
        self.screen = self.label(panel, '', 48)
        self.screen.configure(bg=PANEL)
        self.screen.configure(textvariable=self.display, anchor='e', wraplength=560)
        self.screen.pack(fill='both', expand=True, padx=22, pady=8)
        self.preview = tk.StringVar(value='Natija uchun = yoki Enter bosing')
        tk.Label(panel, textvariable=self.preview, bg=PANEL, fg=MUTED, font=('Segoe UI', 12), anchor='e').pack(fill='x', padx=22, pady=(0, 16))
        keys = tk.Frame(self.body, bg=BG)
        keys.pack(fill='both', expand=True, pady=(0, 12))
        for r, row in enumerate([['AC', '⌫', '%', '÷'], ['7', '8', '9', '×'], ['4', '5', '6', '−'], ['1', '2', '3', '+'], ['00', '0', '.', '=']]):
            keys.rowconfigure(r, weight=1)
            for c, key in enumerate(row):
                keys.columnconfigure(c, weight=1, uniform='key')
                b = self.button(keys, key, lambda k=key: self.key(k), key == '=')
                b.configure(font=('Segoe UI', 23 if key not in ('AC', '⌫') else 16))
                b.grid(row=r, column=c, sticky='nsew', padx=4, pady=4)

    def keyboard(self, event):
        if event.keysym == 'F11':
            self.toggle_fullscreen()
            return 'break'
        if event.keysym == 'Escape' and self.attributes('-fullscreen'):
            self.attributes('-fullscreen', False)
            if self.unlocked:
                self.lock()
            return 'break'
        if self.unlocked:
            if event.keysym == 'Escape':
                self.lock()
            elif event.keysym in ('Return', 'KP_Enter'):
                self.open_file()
                return 'break'
            return
        mapping = {'Return': '=', 'KP_Enter': '=', 'BackSpace': '⌫', 'Escape': 'AC', 'Delete': 'AC'}
        key = mapping.get(event.keysym, event.char)
        key = {'*': '×', '/': '÷', '-': '−', ',': '.'}.get(key, key)
        if key and (key in '0123456789.%+×÷−=' or key in ('AC', '⌫')):
            self.key(key)
            return 'break'

    def key(self, key):
        if key == 'AC':
            self.expression = ''
            self.answered = False
            self.last_calculation = ''
        elif key == '⌫':
            self.expression = self.expression[:-1]
            self.answered = False
        elif key == '=':
            try:
                source = self.expression or '0'
                self.expression = calculate(source)
                self.last_calculation = source + ' ='
                self.answered = True
            except Exception:
                messagebox.showerror('Calculator', 'Hisobni tekshiring. Nolga bo‘lish mumkin emas.', parent=self)
        else:
            if self.answered and (key.isdigit() or key in ('.', ',')):
                self.expression = ''
                self.last_calculation = ''
            self.answered = False
            self.expression = append_key(self.expression, key)
        if self.expression == '1677':
            self.expression = ''
            self.unlocked = True
            self.show_vault()
        else:
            self.display.set(self.expression or '0')
            self.screen.configure(font=('Segoe UI', 48 if len(self.expression) < 16 else 23))
            self.history.set(self.last_calculation)
            try:
                result = calculate(self.expression)
                self.preview.set('= ' + result if not self.answered and result != self.expression else 'Natija' if self.answered else 'Natija uchun = yoki Enter bosing')
            except Exception:
                self.preview.set('Keyingi sonni kiriting')

    def lock(self):
        self.unlocked = False
        self.expression = ''
        self.last_calculation = ''
        self.show_calculator()

    def minimized(self, event):
        if event.widget is self and self.state() == 'iconic' and self.unlocked:
            self.lock()

    def show_vault(self):
        self.clear()
        header = tk.Frame(self.body, bg=BG)
        header.pack(fill='x', padx=18, pady=16)
        self.label(header, 'Fayllar', 27).pack(side='left')
        self.button(header, 'Yopish', self.lock).pack(side='right')
        add_top = self.button(self.body, '+ Qo‘shish', self.pick, True)
        add_top.pack(fill='x', padx=20, pady=(0, 12))
        if self.busy:
            add_top.configure(state='disabled')
        all_files = sorted((p for p in self.storage.glob('*/*') if p.is_file() and p.name != '.importing'), key=lambda p: p.stat().st_mtime, reverse=True)
        self.label(self.body, f'{len(all_files)} ta fayl · {size_text(sum(p.stat().st_size for p in all_files))}', 11, MUTED).pack(anchor='w', padx=22)
        tabs = tk.Frame(self.body, bg=BG)
        tabs.pack(fill='x', padx=18, pady=14)
        for name in ('Barchasi', 'Videolar', 'O‘yin/fayl'):
            self.button(tabs, name, lambda n=name: self.change_filter(n), self.filter == name).pack(side='left', fill='x', expand=True, padx=2)
        self.visible = [p for p in all_files if self.filter == 'Barchasi' or (p.suffix.lower() in VIDEOS) == (self.filter == 'Videolar')]
        frame = tk.Frame(self.body, bg=PANEL)
        frame.pack(fill='both', expand=True, padx=20)
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('Vault.Treeview', background=PANEL, fieldbackground=PANEL, foreground=WHITE, borderwidth=0, rowheight=58, font=('Segoe UI', 12))
        style.configure('Vault.Treeview.Heading', background='#242424', foreground=MUTED, relief='flat', font=('Segoe UI', 10), padding=12)
        style.map('Vault.Treeview', background=[('selected', '#353535')], foreground=[('selected', WHITE)])
        style.map('Vault.Treeview.Heading', background=[('active', '#242424')])
        self.list = ttk.Treeview(frame, columns=('name', 'size', 'open'), show='headings', selectmode='browse', style='Vault.Treeview')
        for column, title, width in [('name', 'FAYL NOMI', 240), ('size', 'HAJMI', 90), ('open', '', 100)]:
            self.list.heading(column, text=title)
            self.list.column(column, width=width, minwidth=60, stretch=column == 'name', anchor='w' if column == 'name' else 'center')
        scroll = tk.Scrollbar(frame, command=self.list.yview, bg=PANEL, troughcolor=BG, activebackground=MUTED)
        scroll.pack(side='right', fill='y')
        self.list.configure(yscrollcommand=scroll.set)
        self.list.pack(fill='both', expand=True)
        for index, p in enumerate(self.visible):
            self.list.insert('', 'end', iid=str(index), values=(p.name, size_text(p.stat().st_size), 'Ochish ↗'))
        if self.visible:
            self.list.selection_set('0')
            self.list.focus('0')
        self.list.bind('<ButtonRelease-1>', self.row_click)
        self.list.bind('<Double-Button-1>', lambda event: self.open_file())
        actions = tk.Frame(self.body, bg=BG)
        actions.pack(fill='x', padx=18, pady=10)
        for label, command in [('Ochish ↗', self.open_file), ('Eksport', self.export), ('O‘chirish', self.delete)]:
            self.button(actions, label, command, label.startswith('Ochish')).pack(side='left', fill='x', expand=True, padx=2)
        self.label(self.body, 'Nusxalanmoqda…' if self.busy else 'Har bir fayl yonidagi Ochish tugmasini bosing', 11, MUTED).pack(pady=4)
        add = self.button(self.body, '+   Fayl qo‘shish', self.pick, True)
        add.pack(fill='x', padx=20, pady=(5, 18))
        if self.busy:
            add.configure(state='disabled')

    def change_filter(self, name):
        self.filter = name
        self.show_vault()

    def selected(self):
        selected = self.list.selection()
        if not selected:
            messagebox.showinfo('Calculator', 'Avval faylni tanlang.', parent=self)
            return None
        return self.visible[int(selected[0])]

    def row_click(self, event):
        row = self.list.identify_row(event.y)
        if row and self.list.identify_column(event.x) == '#3':
            self.list.selection_set(row)
            self.open_file()

    def open_file(self):
        path = self.selected()
        if not path:
            return
        try:
            if not path.is_file():
                raise FileNotFoundError('Fayl topilmadi. Uni qayta qo‘shing.')
            os.startfile(str(path), cwd=str(path.parent))
            # Yield the fullscreen window so the opened app is actually visible.
            self.lock()
            self.attributes('-fullscreen', False)
            self.iconify()
        except OSError as exc:
            if getattr(exc, 'winerror', None) == 1155:
                subprocess.Popen(['rundll32.exe', 'shell32.dll,OpenAs_RunDLL', str(path)])
                self.attributes('-fullscreen', False)
                self.iconify()
                return
            messagebox.showerror('Ochish', f'Fayl ochilmadi. Mos dastur o‘rnatilganini tekshiring.\n{exc}', parent=self)

    def pick(self):
        if self.busy:
            return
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
        self._event_timer = self.after(150, self.process_events)

    def destroy(self):
        if getattr(self, '_event_timer', None):
            self.after_cancel(self._event_timer)
            self._event_timer = None
        super().destroy()

    def close(self):
        if self.busy:
            messagebox.showinfo('Calculator', 'Nusxalash tugashini kuting.', parent=self)
        else:
            self.destroy()


if __name__ == '__main__':
    Calculator().mainloop()
