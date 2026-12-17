import asyncio
import aiohttp
import ninja


async def principal():
    # Uma única sessão é reaproveitada para todas as requisições
    async with aiohttp.ClientSession() as sessao:
        # 1. Busca as ligas e pega a primeira (a liga atual)
        ligas = await ninja.buscar_ligas(sessao)
        print(ligas)
        liga = ligas[0]["id"]

        # 2. Mostra 5 uniques com nome e preço
        itens = await ninja.buscar_itens(sessao, liga, "UniqueWeapons")
        for linha in itens["lines"][:5]:
            print(linha["name"], linha["primaryValue"])

        # 3. Mostra a estrutura da resposta de câmbio, para conferir o formato
        cambio = await ninja.buscar_cambio(sessao, liga, "Currency")
        print(cambio["core"].keys())
        print(cambio["lines"][0])


asyncio.run(principal())