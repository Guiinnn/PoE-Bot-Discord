import asyncio

import aiohttp
import discord
from discord import app_commands

import ninja
import precos


async def sugerir_item(interaction: discord.Interaction, atual: str):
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
