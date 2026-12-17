import os
import asyncio
import logging
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

import ninja
import precos

# Carrega as variáveis do arquivo .env
load_dotenv()

# Configura o log: aparece no terminal e também é gravado em bot.log
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ],
)
log = logging.getLogger("lumerius")

# ID do servidor de testes (guardado no .env, como o token)
ID_SERVIDOR_TESTE = discord.Object(id=int(os.environ["ID_SERVIDOR_TESTE"]))

intents = discord.Intents.default()
bot = commands.Bot(command_prefix=commands.when_mentioned, intents=intents)


@bot.event
async def setup_hook():
    # Copia os comandos para o servidor de teste e sincroniza só lá (atualiza na hora)
    bot.tree.copy_global_to(guild=ID_SERVIDOR_TESTE)
    await bot.tree.sync(guild=ID_SERVIDOR_TESTE)


@bot.event
async def on_ready():
    log.info("Logado como %s", bot.user)


@bot.tree.error
async def ao_ocorrer_erro(interaction: discord.Interaction, erro: app_commands.AppCommandError):
    """Pega qualquer erro não tratado em um comando: registra e avisa o usuário."""
    nome = interaction.command.name if interaction.command else "?"
    log.error("Erro no comando /%s", nome, exc_info=erro)

    mensagem = "Ocorreu um erro inesperado. Tente de novo em instantes."
    # Se já houve "defer", a resposta precisa ir por followup
    if interaction.response.is_done():
        await interaction.followup.send(mensagem)
    else:
        await interaction.response.send_message(mensagem, ephemeral=True)


@bot.tree.command(name="ping", description="Testa se o bot está online")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("pong")


@bot.tree.command(name="preco", description="Consulta o preço de um item do PoE 2")
@app_commands.describe(categoria="Categoria do item", item="Comece a digitar e escolha na lista")
@app_commands.choices(
    categoria=[app_commands.Choice(name=n, value=v) for n, v in precos.CATEGORIAS]
)
async def preco(
    interaction: discord.Interaction, categoria: app_commands.Choice[str], item: str
):
    # Registra quem usou o comando e com quais parâmetros
    log.info("/preco categoria=%s item=%r usuario=%s", categoria.value, item, interaction.user)

    # O Discord exige resposta em 3s; "defer" avisa que a resposta vai demorar
    await interaction.response.defer()

    try:
        async with aiohttp.ClientSession() as sessao:
            # A primeira liga da lista é a liga atual
            ligas = await ninja.buscar_ligas(sessao)
            liga = ligas[0]["id"]

            resultados = await precos.procurar(sessao, liga, categoria.value, item)
            taxa_chaos = await precos.divine_por_chaos(sessao, liga)
    except (aiohttp.ClientError, asyncio.TimeoutError):
        # Erro de rede, timeout ou status HTTP de erro (já registrado no ninja.py)
        await interaction.followup.send(
            "Não consegui consultar o poe.ninja agora. Tente de novo em instantes."
        )
        return

    if not resultados:
        log.info("Nenhum resultado para %r em %s", item, categoria.value)
        await interaction.followup.send(
            f"Nenhum item encontrado para **{item}** em {categoria.name}."
        )
        return

    # Monta uma linha por resultado
    linhas = [
        f"**{nome}**: {precos.formatar_preco(valor, taxa_chaos)}"
        for nome, valor in resultados
    ]
    await interaction.followup.send(f"Liga **{liga}**\n" + "\n".join(linhas))


@preco.autocomplete("item")
async def autocompletar_item(interaction: discord.Interaction, atual: str):
    """Chamado a cada letra digitada no campo "item"; devolve até 25 sugestões."""
    # Categoria que o usuário já escolheu (por isso ela vem antes do item)
    categoria = interaction.namespace.categoria
    categoria = getattr(categoria, "value", categoria)
    if not categoria:
        return []

    try:
        async with aiohttp.ClientSession() as sessao:
            ligas = await ninja.buscar_ligas(sessao)
            nomes = await precos.sugerir_nomes(sessao, ligas[0]["id"], categoria, atual)
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return []

    # O Discord limita nome e valor a 100 caracteres
    return [app_commands.Choice(name=n[:100], value=n[:100]) for n in nomes]


@bot.tree.command(name="top", description="Mostra os itens mais caros de uma categoria")
@app_commands.describe(categoria="Categoria dos itens", quantidade="Quantos itens mostrar (1 a 15)")
@app_commands.choices(
    categoria=[app_commands.Choice(name=n, value=v) for n, v in precos.CATEGORIAS]
)
async def top_itens(
    interaction: discord.Interaction,
    categoria: app_commands.Choice[str],
    quantidade: app_commands.Range[int, 1, 15] = 10,
):
    log.info("/top categoria=%s quantidade=%d usuario=%s", categoria.value, quantidade, interaction.user)

    # O Discord exige resposta em 3s; "defer" avisa que a resposta vai demorar
    await interaction.response.defer()

    try:
        async with aiohttp.ClientSession() as sessao:
            # A primeira liga da lista é a liga atual
            ligas = await ninja.buscar_ligas(sessao)
            liga = ligas[0]["id"]

            itens = await precos.top(sessao, liga, categoria.value, quantidade)
            taxa_chaos = await precos.divine_por_chaos(sessao, liga)
    except (aiohttp.ClientError, asyncio.TimeoutError):
        await interaction.followup.send(
            "Não consegui consultar o poe.ninja agora. Tente de novo em instantes."
        )
        return

    if not itens:
        await interaction.followup.send(f"Nenhum item encontrado em {categoria.name}.")
        return

    # Monta o ranking numerado: "1. Nome: preço"
    linhas = [
        f"{posicao}. **{nome}**: {precos.formatar_preco(valor, taxa_chaos)}"
        for posicao, (nome, valor) in enumerate(itens, start=1)
    ]
    await interaction.followup.send(
        f"**Top {len(itens)} de {categoria.name}** (liga {liga})\n" + "\n".join(linhas)
    )


# log_handler=None: o log já foi configurado acima, então o discord.py não cria outro
bot.run(os.environ["DC_TOKEN"], log_handler=None)