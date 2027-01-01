import asyncio
import logging
from decimal import Decimal

import aiohttp
import discord
from discord import app_commands

import ninja
import precos
from banco import LIMITE_POR_PESSOA, Aviso, Banco, LimiteAtingido
from sugestoes import sugerir_item

log = logging.getLogger("lumerius.avisos")

# Nome da função na tabela de canais
CANAL_AVISOS = "avisos"

CONDICOES = {"acima": "quando passar de", "abaixo": "quando cair abaixo de"}
MOEDAS = {"divine": "Divine", "chaos": "Chaos"}


def opcoes(textos: dict[str, str]):
    return [app_commands.Choice(name=nome, value=valor) for valor, nome in textos.items()]


def formatar_valor(valor: float) -> str:
    """O valor exato que a pessoa digitou, sem arredondar: 5.0 vira "5" e 0.0014 fica igual."""
    texto = format(Decimal(repr(valor)), "f")
    return texto.rstrip("0").rstrip(".") if "." in texto else texto


def descrever(item: str, condicao: str, valor: float, moeda: str) -> str:
    return f"**{item}** {CONDICOES[condicao]} {formatar_valor(valor)} {MOEDAS[moeda]}"


def condicao_atendida(condicao: str, preco: float, limite: float) -> bool:
    """Compara dois valores em Divine."""
    return preco > limite if condicao == "acima" else preco < limite


def eh_administrador(interaction: discord.Interaction) -> bool:
    # Conferido aqui porque cada servidor pode mudar quem enxerga o comando
    return interaction.permissions.administrator


async def responder(interaction: discord.Interaction, texto: str):
    """Responde só para quem usou o comando."""
    if interaction.response.is_done():
        await interaction.followup.send(texto, ephemeral=True)
    else:
        await interaction.response.send_message(texto, ephemeral=True)


class GrupoAviso(app_commands.Group):
    def __init__(self, banco: Banco):
        super().__init__(name="aviso", description="Avisos de preço", guild_only=True)
        self.banco = banco

    @app_commands.command(name="criar", description="Avisa quando o preço de um item mudar")
    @app_commands.describe(
        categoria="Categoria do item",
        item="Comece a digitar e escolha na lista",
        condicao="Subida ou queda",
        valor="Valor que dispara o aviso",
        moeda="Moeda do valor",
    )
    @app_commands.choices(
        categoria=[app_commands.Choice(name=n, value=v) for n, v in precos.CATEGORIAS],
        condicao=opcoes(CONDICOES),
        moeda=opcoes(MOEDAS),
    )
    @app_commands.autocomplete(item=sugerir_item)
    async def criar(
        self,
        interaction: discord.Interaction,
        categoria: app_commands.Choice[str],
        item: str,
        condicao: app_commands.Choice[str],
        valor: app_commands.Range[float, 0.001, 1_000_000.0],
        moeda: app_commands.Choice[str],
    ):
        if self.banco.obter_canal(interaction.guild_id, CANAL_AVISOS) is None:
            await responder(
                interaction,
                "Os avisos estão desligados neste servidor. "
                "Um administrador precisa escolher o canal com `/canal avisos`.",
            )
            return

        # O Discord exige resposta em 3s; "defer" avisa que a resposta vai demorar
        await interaction.response.defer(ephemeral=True)
        try:
            async with aiohttp.ClientSession() as sessao:
                liga = (await ninja.buscar_ligas(sessao))[0]["id"]
                achado = await precos.encontrar(sessao, liga, categoria.value, item)
                taxa_chaos = await precos.divine_por_chaos(sessao, liga)
        except (aiohttp.ClientError, asyncio.TimeoutError):
            await responder(
                interaction, "Não consegui consultar o poe.ninja agora. Tente de novo em instantes."
            )
            return

        if achado is None:
            await responder(
                interaction,
                f"Não achei esse item em {categoria.name}. Escolha um nome da lista de sugestões.",
            )
            return

        if moeda.value == "chaos" and not taxa_chaos:
            await responder(interaction, "O Chaos está sem cotação agora. Use o valor em Divine.")
            return
        limite = valor * taxa_chaos if moeda.value == "chaos" else valor

        texto = descrever(achado.nome, condicao.value, valor, moeda.value)
        preco_atual = precos.formatar_preco(achado.preco, taxa_chaos)
        if condicao_atendida(condicao.value, achado.preco, limite):
            await responder(
                interaction,
                f"Não criei o aviso: {texto} já é verdade. O preço agora é {preco_atual}.",
            )
            return

        try:
            numero = self.banco.criar_aviso(
                servidor=interaction.guild_id,
                usuario=interaction.user.id,
                liga=liga,
                categoria=categoria.value,
                item_id=achado.id,
                item_nome=achado.nome,
                condicao=condicao.value,
                valor=valor,
                moeda=moeda.value,
            )
        except LimiteAtingido:
            await responder(
                interaction,
                f"Você já tem {LIMITE_POR_PESSOA} avisos neste servidor, que é o máximo. "
                "Apague um com `/aviso apagar`.",
            )
            return

        log.info("Aviso %d criado no servidor %d", numero, interaction.guild_id)
        await responder(
            interaction, f"Aviso `{numero}` criado: {texto}. O preço agora é {preco_atual}."
        )

    @app_commands.command(name="listar", description="Mostra seus avisos neste servidor")
    @app_commands.describe(membro="Só para administradores: ver os avisos de outra pessoa")
    async def listar(self, interaction: discord.Interaction, membro: discord.User | None = None):
        dono = membro or interaction.user
        if dono.id != interaction.user.id and not eh_administrador(interaction):
            await responder(interaction, "Só um administrador pode ver os avisos de outra pessoa.")
            return

        avisos = self.banco.listar_avisos(interaction.guild_id, dono.id)
        if not avisos:
            await responder(interaction, "Nenhum aviso ativo.")
            return
        await responder(interaction, "\n".join(self._linha(a) for a in avisos))

    @staticmethod
    def _linha(aviso: Aviso) -> str:
        return f"`{aviso.id}` {descrever(aviso.item_nome, aviso.condicao, aviso.valor, aviso.moeda)}"

    @app_commands.command(name="apagar", description="Apaga um aviso pelo número")
    @app_commands.describe(numero="Número que aparece em /aviso listar")
    async def apagar(
        self, interaction: discord.Interaction, numero: app_commands.Range[int, 1]
    ):
        dono = None if eh_administrador(interaction) else interaction.user.id
        if self.banco.apagar_aviso(interaction.guild_id, numero, dono):
            log.info("Aviso %d apagado no servidor %d", numero, interaction.guild_id)
            await responder(interaction, f"Aviso `{numero}` apagado.")
        else:
            # Mesma resposta para aviso inexistente e de outra pessoa, para não revelar qual é
            await responder(interaction, f"Não achei um aviso seu com o número `{numero}`.")


class GrupoCanal(app_commands.Group):
    def __init__(self, banco: Banco):
        super().__init__(
            name="canal",
            description="Escolhe onde o bot publica",
            guild_only=True,
            default_permissions=discord.Permissions(administrator=True),
        )
        self.banco = banco

    @app_commands.command(name="avisos", description="Escolhe o canal dos avisos de preço")
    @app_commands.describe(canal="Canal onde os avisos vão chegar")
    async def avisos(self, interaction: discord.Interaction, canal: discord.TextChannel):
        if not eh_administrador(interaction):
            await responder(interaction, "Só um administrador pode escolher o canal.")
            return

        permissoes = canal.permissions_for(canal.guild.me)
        if not (permissoes.view_channel and permissoes.send_messages):
            await responder(
                interaction, f"Não tenho permissão para escrever em {canal.mention}. Escolha outro."
            )
            return

        self.banco.definir_canal(interaction.guild_id, CANAL_AVISOS, canal.id)
        log.info("Canal de avisos definido no servidor %d", interaction.guild_id)
        await responder(interaction, f"Os avisos de preço vão chegar em {canal.mention}.")
