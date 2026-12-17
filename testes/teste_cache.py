import asyncio
import time
import aiohttp
import ninja


async def principal():
    async with aiohttp.ClientSession() as sessao:
        for tentativa in (1, 2):
            inicio = time.perf_counter()
            await ninja.buscar_ligas(sessao)
            print(f"Consulta {tentativa}: {time.perf_counter() - inicio:.3f}s")

        # Para a próxima etapa: veja como o câmbio guarda os nomes
        liga = (await ninja.buscar_ligas(sessao))[0]["id"]
        cambio = await ninja.buscar_cambio(sessao, liga, "Currency")
        print(cambio["core"]["primary"])
        print(str(cambio["core"]["items"])[:400])


asyncio.run(principal())