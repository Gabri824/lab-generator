"""
tests/test_proposte_cpp.py
Proposte di reti per Customer-Provider-Peer (opzioni_policy_bgp): i clienti valgono per tutto l'AS.
Kite (prova intermedia 10-11-2026): AS40 è cliente di as3r1; as3r2, verso il provider AS1 e il peer
AS30, deve proporre anche le reti di AS40 e il link fra AS3 e AS40, non i link di AS40 con altri AS.
"""
import os
import unittest

import _comune as c
from core import operazioni as op

KITE = os.path.join(c.TESTS, 'fixtures', 'policy', 'kite_cpp')


def _proposte(router):
    return {x['rete']: (x['tipo'], x['proposta']) for x in op.opzioni_policy_bgp(c.core.leggi_stato(KITE), router)['reti']}


class TestClientiDellAs(unittest.TestCase):

    def test_cliente_attaccato_a_un_altro_router_dello_stesso_as(self):
        p = _proposte('as3r2')
        self.assertEqual(('cliente', True), p['40.0.0.0/8'])
        self.assertEqual(('cliente', True), p['10.20.40.0/30'])      # link fra AS3 (as3r1) e il cliente
        self.assertNotIn('10.30.40.0/30', p)                          # link del cliente con AS30: no
        self.assertNotIn('10.30.40.4/30', p)
        self.assertEqual(('propria', True), p['3.1.3.0/30'])
        self.assertEqual(('link', False), p['10.3.30.0/30'])          # link con il peer: come prima

    def test_router_con_il_cliente_come_prima(self):
        p = _proposte('as3r1')
        self.assertEqual(('link', True), p['10.20.40.0/30'])
        self.assertEqual(('cliente', True), p['40.0.0.0/8'])

    def test_senza_clienti_nessuna_rete_cliente(self):
        self.assertFalse([r for r, (tipo, _) in _proposte('as40r1').items() if tipo == 'cliente'])


if __name__ == '__main__':
    unittest.main()
