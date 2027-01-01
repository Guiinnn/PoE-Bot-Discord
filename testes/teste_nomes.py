"""Erro 001: itens de câmbio apareciam com o código no lugar do nome.

Não usa internet. Rodar na raiz do projeto:
    python -m unittest testes.teste_nomes
"""
import unittest
from unittest.mock import AsyncMock, patch

import precos

# Mesmo formato do poe.ninja: "core.items" só traz as moedas de referência,
# e a lista completa de nomes fica em "items", na raiz da resposta.
RESPOSTA = {
    "core": {"items": [{"id": "divine", "name": "Divine Orb"}]},
    "items": [
        {"id": "divine", "name": "Divine Orb"},
        {"id": "mirror", "name": "Mirror of Kalandra"},
    ],
    "lines": [
        {"id": "divine", "primaryValue": 1},
        {"id": "mirror", "primaryValue": 3463.0},
    ],
}


class TesteNomes(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.resposta = RESPOSTA
        simulacao = patch("precos.ninja.buscar_cambio", AsyncMock(side_effect=lambda *_: self.resposta))
        simulacao.start()
        self.addCleanup(simulacao.stop)

    async def test_top_mostra_o_nome(self):
        itens = await precos.top(None, "Liga", "Currency")
        self.assertEqual(itens, [("Mirror of Kalandra", 3463.0), ("Divine Orb", 1)])

    async def test_busca_pelo_nome_completo(self):
        achados = await precos.procurar(None, "Liga", "Currency", "mirror of kalandra")
        self.assertEqual(achados, [("Mirror of Kalandra", 3463.0)])

    async def test_sugestao_mostra_o_nome(self):
        nomes = await precos.sugerir_nomes(None, "Liga", "Currency", "kalandra")
        self.assertEqual(nomes, ["Mirror of Kalandra"])

    async def test_item_sem_nome_fica_registrado_no_log(self):
        self.resposta = {**RESPOSTA, "lines": [{"id": "novo-item", "primaryValue": 2}]}
        with self.assertLogs("lumerius.precos", "WARNING") as registro:
            itens = await precos.top(None, "Liga", "Currency")
        self.assertEqual(itens, [("novo-item", 2)])
        self.assertIn("novo-item", registro.output[0])


if __name__ == "__main__":
    unittest.main()
