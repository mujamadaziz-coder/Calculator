import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
import tkinter as tk
from calculator import calculate, import_file, Calculator


class Checks(unittest.TestCase):
    def test_arithmetic(self):
        for source, result in [('2+3×4', '14'), ('8÷2×3', '12'), ('0.1+0.2', '0.3'), ('-5+2', '-3'), ('50%×200', '100'), ('7-10', '-3'), ('1÷4', '0.25')]:
            with self.subTest(source=source):
                self.assertEqual(calculate(source), result)
        for source in ('1÷0', '2+', '1..5', '', '__import__("os")'):
            with self.subTest(source=source), self.assertRaises(Exception):
                calculate(source)

    def test_file_copy_duplicates_and_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / 'vault'
            vault.mkdir()
            source = root / 'video.mp4'
            payload = bytes(range(256)) * 1024
            source.write_bytes(payload)
            import_file(source, vault)
            import_file(source, vault)
            files = list(vault.glob('*/*'))
            self.assertEqual(len(files), 2)
            self.assertTrue(all(p.read_bytes() == payload for p in files))
            with self.assertRaises(OSError):
                import_file(root / 'missing', vault)
            self.assertEqual(len(list(vault.iterdir())), 2)
            self.assertEqual(source.read_bytes(), payload)

    def test_ui_unlock_and_relock(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Calculator(storage=tmp)
            try:
                app.update()
                self.assertTrue(app.attributes('-fullscreen'))
                app.toggle_fullscreen()
                app.update()
                self.assertFalse(app.attributes('-fullscreen'))
                for key in '1677':
                    app.key(key)
                self.assertTrue(app.unlocked)
                self.assertEqual(app.visible, [])
                sample = Path(tmp) / 'sample.txt'
                sample.write_text('Sample', encoding='utf-8')
                with patch.object(app, 'selected', return_value=sample), patch('calculator.os.startfile') as opened:
                    app.open_file()
                    opened.assert_called_once_with(str(sample), cwd=str(sample.parent))
                self.assertFalse(app.unlocked)
                app.lock()
                self.assertFalse(app.unlocked)
                self.assertEqual(app.display.get(), '0')
            finally:
                app.destroy()

    def test_calculator_buttons_and_keyboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Calculator(storage=tmp)
            try:
                def buttons(widget):
                    result = {}
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Button):
                            result[child.cget('text')] = child
                        result.update(buttons(child))
                    return result
                keys = buttons(app)
                for sequence, expected in [(['2', '+', '3', '='], '5'), (['9', '−', '4', '='], '5'), (['2', '−', '5', '='], '-3'), (['8', '×', '−', '2', '='], '-16'), (['.', '5', '+', '.', '2', '='], '0.7')]:
                    keys['AC'].invoke()
                    for key in sequence:
                        keys[key].invoke()
                    self.assertEqual(app.display.get(), expected)
                keys['AC'].invoke()
                for char in '12+7':
                    app.keyboard(SimpleNamespace(keysym=char, char=char))
                self.assertEqual(app.preview.get(), '= 19')
                app.keyboard(SimpleNamespace(keysym='Return', char='\r'))
                self.assertEqual(app.display.get(), '19')
                keys['−'].invoke()
                keys['9'].invoke()
                keys['='].invoke()
                self.assertEqual(app.display.get(), '10')
            finally:
                app.destroy()

    def test_open_button_targets_clicked_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / 'vault'
            source = root / 'A document with spaces.txt'
            source.write_text('Open button test', encoding='utf-8')
            import_file(source, vault)
            app = Calculator(storage=vault)
            try:
                for key in '1677':
                    app.key(key)
                app.update()
                target = app.visible[0]
                x, y, width, height = app.list.bbox('0', 'open')
                with patch('calculator.os.startfile') as opened, patch.object(app, 'iconify') as minimized:
                    app.row_click(SimpleNamespace(x=x + width // 2, y=y + height // 2))
                    opened.assert_called_once_with(str(target), cwd=str(target.parent))
                    minimized.assert_called_once()
                self.assertFalse(app.unlocked)
                self.assertFalse(app.attributes('-fullscreen'))
            finally:
                app.destroy()


if __name__ == '__main__':
    unittest.main()
