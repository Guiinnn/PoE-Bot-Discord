"""Nomes repetidos (erro 004), contato e respostas sem preço.

Não usa internet. Rodar na raiz do projeto:
    python -m unittest testes.teste_base
"""
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import ninja
import precos
from cache import CacheTTL


def sessao_falsa(dados):
    """Imita a sessão do aiohttp, devolvendo sempre os mesmos dados."""
    resposta = MagicMock()
    resposta.json = AsyncMock(return_value=dados)
    sessao = MagicMock()
    sessao.get.return_value.__aenter__ = AsyncMock(return_value=resposta)
    sessao.get.return_value.__aexit__ = AsyncMock(return_value=False)
    return sessao


class TesteNomesRepetidos(unittest.IsolatedAsyncioTestCase):
    async def test_mostra_a_base_so_quando_o_nome_se_repete(self):
        linhas = [
            {"detailsId": "a", "name": "Brain Rattler", "baseType": "Runeforged Studded Greatclub", "primaryValue": 0.27},
            {"detailsId": "b", "name": "Brain Rattler", "baseType": "Studded Greatclub", "primaryValue": 0.003},
            {"detailsId": "c", "name": "Makoto", "baseType": "Quarterstaff", "primaryValue": 5},
        ]
        with patch("precos.ninja.buscar_itens", AsyncMock(return_value={"lines": linhas})):
            itens = await precos.carregar(None, "Liga", "UniqueWeapons")
        self.assertEqual(
            itens,
            [
                ("Brain Rattler (Runeforged Studded Greatclub)", 0.27),
                ("Brain Rattler (Studded Greatclub)", 0.003),
                ("Makoto", 5),
            ],
        )


class TesteConsulta(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Cache próprio, para um teste não aproveitar a resposta do outro
        troca = patch("ninja.cache", CacheTTL(ttl_segundos=600))
        troca.start()
        self.addCleanup(troca.stop)

    async def test_informa_o_projeto_como_contato(self):
        sessao = sessao_falsa([])
        await ninja.buscar_ligas(sessao)
        agente = sessao.get.call_args.kwargs["headers"]["User-Agent"]
        self.assertIn("https://github.com/Guiinnn/PoE-Bot-Discord", agente)

    async def test_resposta_sem_preco_fica_no_log_uma_vez(self):
        for linhas in ([], [{"name": "Makoto"}]):
            with self.subTest(linhas=linhas), patch("ninja.cache", CacheTTL(ttl_segundos=600)):
                sessao = sessao_falsa({"lines": linhas})
                with self.assertLogs("lumerius.ninja", "WARNING") as registro:
                    await ninja.buscar_itens(sessao, "Liga", "UniqueWeapons")
                    await ninja.buscar_itens(sessao, "Liga", "UniqueWeapons")
                self.assertEqual(len(registro.output), 1)
                self.assertIn("UniqueWeapons", registro.output[0])

    async def test_resposta_com_preco_nao_gera_aviso(self):
        sessao = sessao_falsa({"lines": [{"name": "Makoto", "primaryValue": 5}]})
        with self.assertNoLogs("lumerius.ninja", "WARNING"):
            await ninja.buscar_itens(sessao, "Liga", "UniqueWeapons")


if __name__ == "__main__":
    unittest.main()
