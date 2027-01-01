"""Cadastro dos avisos de preço, sem Discord e sem internet.

Rodar na raiz do projeto:
    python -m unittest testes.teste_avisos
"""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import discord
from discord import app_commands

import banco as modulo_banco
from banco import Banco, LimiteAtingido
from comandos_avisos import CANAL_AVISOS, GrupoAviso, GrupoCanal, formatar_valor
from precos import Item

ANA, BIA = 101, 102
SERVIDOR, OUTRO_SERVIDOR = 1, 2


def novo_aviso(banco, servidor=SERVIDOR, usuario=ANA, item="Makoto"):
    return banco.criar_aviso(
        servidor=servidor, usuario=usuario, liga="Liga", categoria="UniqueWeapons",
        item_id="makoto-quarterstaff", item_nome=item, condicao="acima", valor=9.5, moeda="divine",
    )


class TesteBanco(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = Path(pasta.name) / "teste.db"
        self.banco = Banco(self.caminho)
        # No Windows, a pasta só pode ser apagada com o arquivo fechado
        self.addCleanup(lambda: self.banco.fechar())

    def test_continua_depois_de_reiniciar(self):
        numero = novo_aviso(self.banco)
        self.banco.definir_canal(SERVIDOR, CANAL_AVISOS, 55)
        self.banco.fechar()
        self.banco = Banco(self.caminho)
        aviso = self.banco.listar_avisos(SERVIDOR, ANA)[0]
        self.assertEqual((aviso.id, aviso.item_nome, aviso.valor), (numero, "Makoto", 9.5))
        self.assertEqual(self.banco.obter_canal(SERVIDOR, CANAL_AVISOS), 55)

    def test_limite_vale_por_pessoa_e_por_servidor(self):
        self.assertEqual(modulo_banco.LIMITE_POR_PESSOA, 10)
        for _ in range(modulo_banco.LIMITE_POR_PESSOA):
            ultimo = novo_aviso(self.banco)
        with self.assertRaises(LimiteAtingido):
            novo_aviso(self.banco)
        novo_aviso(self.banco, usuario=BIA)
        novo_aviso(self.banco, servidor=OUTRO_SERVIDOR)
        # Apagar um abre vaga, e o número antigo não é reaproveitado
        self.assertTrue(self.banco.apagar_aviso(SERVIDOR, ultimo, ANA))
        self.assertGreater(novo_aviso(self.banco), ultimo)

    def test_so_o_dono_apaga_e_so_no_servidor_dele(self):
        numero = novo_aviso(self.banco)
        self.assertFalse(self.banco.apagar_aviso(SERVIDOR, numero, BIA))
        self.assertFalse(self.banco.apagar_aviso(OUTRO_SERVIDOR, numero, ANA))
        self.assertFalse(self.banco.apagar_aviso(OUTRO_SERVIDOR, numero, None))
        self.assertEqual(len(self.banco.listar_avisos(SERVIDOR, ANA)), 1)
        self.assertTrue(self.banco.apagar_aviso(SERVIDOR, numero, None))

    def test_trocar_o_canal_substitui_o_anterior(self):
        self.assertIsNone(self.banco.obter_canal(SERVIDOR, CANAL_AVISOS))
        self.banco.definir_canal(SERVIDOR, CANAL_AVISOS, 55)
        self.banco.definir_canal(SERVIDOR, CANAL_AVISOS, 66)
        self.assertEqual(self.banco.obter_canal(SERVIDOR, CANAL_AVISOS), 66)
        self.assertIsNone(self.banco.obter_canal(OUTRO_SERVIDOR, CANAL_AVISOS))


class TesteValor(unittest.TestCase):
    def test_mostra_o_valor_sem_arredondar(self):
        casos = {5.0: "5", 100.0: "100", 0.25: "0.25", 0.0014: "0.0014", 9.9999: "9.9999",
                 0.00001: "0.00001", 1_000_000.0: "1000000"}
        for valor, texto in casos.items():
            with self.subTest(valor=valor):
                self.assertEqual(formatar_valor(valor), texto)


def interacao(usuario=ANA, administrador=False):
    """Imita a interação do Discord; as respostas ficam em .textos."""
    falsa = MagicMock()
    falsa.guild_id = SERVIDOR
    falsa.user.id = usuario
    falsa.permissions = discord.Permissions(administrator=administrador)
    falsa.textos = []
    respondida = False

    async def adiar(**opcoes):
        nonlocal respondida
        respondida = True
        assert opcoes["ephemeral"]

    async def enviar(texto, ephemeral=False):
        assert ephemeral, "a resposta deve aparecer só para quem usou o comando"
        falsa.textos.append(texto)

    falsa.response.is_done = lambda: respondida
    falsa.response.defer = adiar
    falsa.response.send_message = enviar
    falsa.followup.send = enviar
    return falsa


def escolha(valor):
    return app_commands.Choice(name=valor, value=valor)


class TesteComandos(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.banco = Banco(":memory:")
        self.addCleanup(self.banco.fechar)
        self.aviso = GrupoAviso(self.banco)
        self.canal = GrupoCanal(self.banco)
        self.ligas = AsyncMock(return_value=[{"id": "Liga"}])
        itens = [Item("makoto-quarterstaff", "Makoto", 5), Item("chaos", "Chaos Orb", 0.05)]
        self.taxa = AsyncMock(return_value=0.05)
        for alvo, simulado in (
            ("precos.ninja.buscar_ligas", self.ligas),
            ("precos.carregar_itens", AsyncMock(return_value=itens)),
            ("precos.divine_por_chaos", self.taxa),
        ):
            troca = patch(alvo, simulado)
            troca.start()
            self.addCleanup(troca.stop)

    async def criar(self, item="Makoto", condicao="acima", valor=9.5, moeda="divine", usuario=ANA):
        falsa = interacao(usuario)
        await self.aviso.criar.callback(
            self.aviso, falsa, escolha("UniqueWeapons"), item, escolha(condicao), valor, escolha(moeda)
        )
        self.assertEqual(len(falsa.textos), 1)
        return falsa.textos[0]

    def ligar_canal(self):
        self.banco.definir_canal(SERVIDOR, CANAL_AVISOS, 55)

    async def test_sem_canal_explica_como_ligar(self):
        self.assertIn("/canal avisos", await self.criar())
        self.assertEqual(self.banco.listar_avisos(SERVIDOR, ANA), [])

    async def test_cria_e_lista(self):
        self.ligar_canal()
        texto = await self.criar(item="makoto")
        self.assertIn("**Makoto** quando passar de 9.5 Divine", texto)
        self.assertIn("5.00 Divine", texto)
        aviso = self.banco.listar_avisos(SERVIDOR, ANA)[0]
        self.assertEqual((aviso.item_id, aviso.liga), ("makoto-quarterstaff", "Liga"))
        falsa = interacao()
        await self.aviso.listar.callback(self.aviso, falsa)
        self.assertIn(f"`{aviso.id}` **Makoto**", falsa.textos[0])

    async def test_valor_em_chaos_usa_a_cotacao(self):
        self.ligar_canal()
        # Makoto vale 5 Divine, ou 100 Chaos
        self.assertIn("criado", await self.criar(valor=101, moeda="chaos"))
        self.assertIn("já é verdade", await self.criar(valor=99, moeda="chaos"))
        self.taxa.return_value = None
        self.assertIn("sem cotação", await self.criar(valor=101, moeda="chaos"))

    async def test_recusa_condicao_ja_atendida(self):
        self.ligar_canal()
        self.assertIn("já é verdade", await self.criar(condicao="acima", valor=4))
        self.assertIn("já é verdade", await self.criar(condicao="abaixo", valor=6))
        self.assertIn("criado", await self.criar(condicao="abaixo", valor=4))

    async def test_item_desconhecido_e_site_fora_do_ar(self):
        self.ligar_canal()
        self.assertIn("Não achei", await self.criar(item="mak"))
        self.ligas.side_effect = aiohttp.ClientError
        self.assertIn("poe.ninja", await self.criar())
        self.assertEqual(self.banco.listar_avisos(SERVIDOR, ANA), [])

    async def test_limite_e_explicado(self):
        self.ligar_canal()
        for _ in range(modulo_banco.LIMITE_POR_PESSOA):
            await self.criar()
        self.assertIn("máximo", await self.criar())

    async def test_ver_e_apagar_de_outra_pessoa_so_administrador(self):
        numero = novo_aviso(self.banco)
        dona = SimpleNamespace(id=ANA)

        bia = interacao(BIA)
        await self.aviso.listar.callback(self.aviso, bia, dona)
        await self.aviso.apagar.callback(self.aviso, bia, numero)
        self.assertIn("Só um administrador", bia.textos[0])
        self.assertIn("Não achei", bia.textos[1])
        self.assertEqual(len(self.banco.listar_avisos(SERVIDOR, ANA)), 1)

        admin = interacao(BIA, administrador=True)
        await self.aviso.listar.callback(self.aviso, admin, dona)
        await self.aviso.apagar.callback(self.aviso, admin, numero)
        self.assertIn("Makoto", admin.textos[0])
        self.assertIn("apagado", admin.textos[1])

    async def test_canal_exige_administrador_e_permissao_de_escrita(self):
        canal = MagicMock(id=77, mention="<#77>")
        canal.permissions_for.return_value = discord.Permissions(view_channel=True)
        comum, admin = interacao(), interacao(administrador=True)
        await self.canal.avisos.callback(self.canal, comum, canal)
        await self.canal.avisos.callback(self.canal, admin, canal)
        self.assertIn("Só um administrador", comum.textos[0])
        self.assertIn("Não tenho permissão", admin.textos[0])
        self.assertIsNone(self.banco.obter_canal(SERVIDOR, CANAL_AVISOS))

        canal.permissions_for.return_value = discord.Permissions(view_channel=True, send_messages=True)
        await self.canal.avisos.callback(self.canal, admin, canal)
        self.assertEqual(self.banco.obter_canal(SERVIDOR, CANAL_AVISOS), 77)


if __name__ == "__main__":
    unittest.main()
