"""Ordem da busca e erro 002 (item de câmbio sem preço).

Não usa internet. Rodar na raiz do projeto:
    python -m unittest testes.teste_busca
"""
import unittest
from unittest.mock import AsyncMock, patch

import precos


def resposta(*itens):
    """Monta uma resposta de câmbio a partir de (id, nome, preço ou None)."""
    linhas = []
    for id_, _, preco in itens:
        # O poe.ninja omite o campo quando o item não tem preço
        linhas.append({"id": id_} if preco is None else {"id": id_, "primaryValue": preco})
    return {"items": [{"id": i, "name": n} for i, n, _ in itens], "lines": linhas}


PERFEITA = ("perfect-chaos", "Perfect Chaos Orb", 3.88)
MAIOR = ("greater-chaos", "Greater Chaos Orb", 0.16)
COMUM = ("chaos", "Chaos Orb", 0.05)


class TesteBusca(unittest.IsolatedAsyncioTestCase):
    def simular(self, *itens):
        simulacao = patch("precos.ninja.buscar_cambio", AsyncMock(return_value=resposta(*itens)))
        simulacao.start()
        self.addCleanup(simulacao.stop)

    async def test_nome_exato_vem_primeiro_no_preco(self):
        self.simular(MAIOR, COMUM, PERFEITA)
        achados = await precos.procurar(None, "Liga", "Currency", "caos")
        self.assertEqual([n for n, _ in achados], ["Chaos Orb", "Perfect Chaos Orb", "Greater Chaos Orb"])

    async def test_nome_exato_vem_primeiro_nas_sugestoes(self):
        self.simular(MAIOR, COMUM, PERFEITA)
        nomes = await precos.sugerir_nomes(None, "Liga", "Currency", "caos")
        self.assertEqual(nomes, ["Chaos Orb", "Perfect Chaos Orb", "Greater Chaos Orb"])

    async def test_nome_exato_nao_e_cortado_pelo_limite(self):
        self.simular(MAIOR, COMUM, PERFEITA)
        achados = await precos.procurar(None, "Liga", "Currency", "chaos orb", limite=1)
        self.assertEqual(achados, [("Chaos Orb", 0.05)])

    async def test_nome_que_comeca_com_o_texto_vem_antes(self):
        self.simular(MAIOR, COMUM, PERFEITA)
        achados = await precos.procurar(None, "Liga", "Currency", "chaos")
        self.assertEqual([n for n, _ in achados], ["Chaos Orb", "Perfect Chaos Orb", "Greater Chaos Orb"])

    async def test_empate_segue_do_mais_caro_ao_mais_barato(self):
        self.simular(MAIOR, COMUM, PERFEITA)
        achados = await precos.procurar(None, "Liga", "Currency", "orb")
        self.assertEqual([n for n, _ in achados], ["Perfect Chaos Orb", "Greater Chaos Orb", "Chaos Orb"])

    async def test_item_sem_preco_fica_fora_sem_quebrar(self):
        self.simular(("exalted", "Exalted Orb", None), COMUM)
        self.assertEqual(await precos.top(None, "Liga", "Currency"), [("Chaos Orb", 0.05)])

    async def test_chaos_sem_preco_mostra_valor_em_divine(self):
        self.simular(("chaos", "Chaos Orb", None))
        taxa = await precos.divine_por_chaos(None, "Liga")
        self.assertIsNone(taxa)
        self.assertEqual(precos.formatar_preco(0.5, taxa), "0.50 Divine")


if __name__ == "__main__":
    unittest.main()
