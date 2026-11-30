"""Test per l'esecuzione dei comandi Kathará dalla GUI (prompt su stdin e suggerimenti)."""
import sys
import unittest

from gui import kathara


class TestKatharaEsegui(unittest.TestCase):
    def test_esegui_senza_stdin_riceve_eof(self):
        rc, out = kathara.esegui([sys.executable, '-c', 'input("prompt: ")'], timeout=5)
        self.assertNotEqual(rc, 0)
        self.assertIn('EOFError', out)

    def test_esegui_con_stdin_testo_risponde_al_prompt(self):
        script = 'a = input("p1: "); b = input("p2: "); print(a + ":" + b)'
        rc, out = kathara.esegui([sys.executable, '-c', script], timeout=5, stdin_testo='n\n' * 5)
        self.assertEqual(rc, 0)
        self.assertIn('n:n', out)

    def test_suggerimento_pull_eoferror(self):
        msg = (
            "A new version of image `kathara/base` has been found on Docker Hub. "
            "Do you want to pull it? [y/n]: CRITICAL (EOFError) EOF when reading a line"
        )
        s = kathara.suggerimento(msg)
        self.assertIsNotNone(s)
        self.assertIn('docker pull kathara/base', s)
