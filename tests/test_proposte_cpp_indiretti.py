"""
tests/test_proposte_cpp_indiretti.py
Proposte di reti per Customer-Provider-Peer (opzioni_policy_bgp): i clienti dei clienti, a ogni livello.
Pear-to-pear (2020-12-18): AS100 è cliente di AS10, cliente di AS1; AS200 è cliente di AS20, cliente
di AS2; ASBOH (AS137) è cliente di AS2; peer AS1-AS2 e AS10-AS200. Verso il peer, r1 deve proporre
anche le reti di AS100 e r2 quelle di AS200; non i link dei clienti con i loro peer (F, r10-r200).
"""
import os
import unittest

import _comune as c
from core import operazioni as op

PEAR = os.path.join(c.TESTS, 'fixtures', 'policy', 'pear_cpp')


def _proposte(router):
    return {x['rete']: (x['tipo'], x['proposta']) for x in op.opzioni_policy_bgp(c.core.leggi_stato(PEAR), router)['reti']}


class TestClientiIndiretti(unittest.TestCase):

    def test_provider_di_secondo_livello(self):
        p = _proposte('r1')
        self.assertEqual(('cliente', True), p['100.10.0.0/16'])     # cliente diretto, come prima
        self.assertEqual(('cliente', True), p['100.100.0.0/16'])    # cliente del cliente
        self.assertEqual(('cliente', True), p['50.10.100.0/24'])    # link fra AS10 e AS100
        self.assertNotIn('50.10.200.0/24', p)                        # link di AS10 con il suo peer AS200

    def test_due_clienti_diretti_e_uno_indiretto(self):
        p = _proposte('r2')
        for rete in ('100.20.0.0/16', '193.204.0.0/15', '100.200.0.0/16', '50.20.200.0/24'):
            self.assertEqual(('cliente', True), p[rete], rete)
        self.assertNotIn('50.10.200.0/24', p)                        # link di AS200 con il peer AS10
        self.assertNotIn('100.100.0.0/16', p)                        # cliente dell'altro lato

    def test_un_solo_livello_come_prima(self):
        p = _proposte('r10')
        self.assertEqual(('cliente', True), p['100.100.0.0/16'])
        self.assertNotIn('100.200.0.0/16', p)                        # il peer non è un cliente
        self.assertEqual(('link', False), p['50.10.200.0/24'])

    def test_senza_clienti(self):
        for r in ('r100', 'r200', 'b03'):
            self.assertFalse([x for x, (tipo, _) in _proposte(r).items() if tipo == 'cliente'], r)


if __name__ == '__main__':
    unittest.main()
