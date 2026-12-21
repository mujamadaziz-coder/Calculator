import tempfile
import unittest
from pathlib import Path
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
                for key in '1677':
                    app.key(key)
                self.assertTrue(app.unlocked)
                self.assertEqual(app.visible, [])
                app.lock()
                self.assertFalse(app.unlocked)
                self.assertEqual(app.display.get(), '0')
            finally:
                app.destroy()


if __name__ == '__main__':
    unittest.main()
