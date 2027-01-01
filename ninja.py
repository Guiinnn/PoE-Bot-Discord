import logging
import aiohttp
from cache import CacheTTL

# Logger deste módulo (em Go: log/slog com um atributo "modulo")
log = logging.getLogger("lumerius.ninja")

# Endereço base da API de economia do PoE 2 no poe.ninja
URL_BASE = "https://poe.ninja/poe2/api/economy"

# O poe.ninja pede um User-Agent que identifique o app e um contato
CABECALHOS = {"User-Agent": "LumeriusBot/0.1 (contact: https://github.com/Guiinnn/PoE-Bot-Discord)"}

# Tempo máximo de espera por uma resposta (15 segundos)
TEMPO_LIMITE = aiohttp.ClientTimeout(total=15)

# Os dados do PoE 2 atualizam cerca de 1 vez por hora; 10 minutos é um bom meio-termo
cache = CacheTTL(ttl_segundos=600)


def _avisar_se_sem_precos(dados, caminho: str, parametros: dict):
    """Sem isso, uma mudança no formato do poe.ninja só pareceria uma lista vazia."""
    if "lines" in dados and not any(
        linha.get("primaryValue") is not None for linha in dados["lines"]
    ):
        log.warning("Resposta sem nenhum preço: %s %s", caminho, parametros)


async def _buscar(sessao: aiohttp.ClientSession, caminho: str, **parametros):
    """Faz uma requisição GET, usando o cache quando possível."""
    # A chave identifica a consulta: caminho + parâmetros (ordenados)
    chave = (caminho, tuple(sorted(parametros.items())))

    # 1. Se já temos a resposta guardada e válida, devolve sem chamar a API
    em_cache = cache.obter(chave)
    if em_cache is not None:
        log.debug("Cache: %s %s", caminho, parametros)
        return em_cache

    # 2. Senão, consulta a API
    log.info("Consultando poe.ninja: %s %s", caminho, parametros)
    url = f"{URL_BASE}/{caminho}"
    try:
        async with sessao.get(
            url, params=parametros, headers=CABECALHOS, timeout=TEMPO_LIMITE
        ) as resposta:
            resposta.raise_for_status()
            dados = await resposta.json()
    except Exception as erro:
        # Registra e repassa o erro para quem chamou tratar
        log.warning("Falha ao consultar %s %s: %r", caminho, parametros, erro)
        raise

    _avisar_se_sem_precos(dados, caminho, parametros)

    # 3. Guarda para as próximas consultas
    cache.guardar(chave, dados)
    return dados


async def buscar_ligas(sessao):
    """Lista as ligas ativas. A primeira da lista é a liga atual."""
    return await _buscar(sessao, "leagues")


async def buscar_itens(sessao, liga: str, tipo: str):
    """Preços de itens (uniques etc.) de uma categoria, ex.: UniqueWeapons."""
    return await _buscar(
        sessao, "stash/current/item/overview", league=liga, type=tipo
    )


async def buscar_cambio(sessao, liga: str, tipo: str):
    """Preços de currency e similares (Currency, Fragments, Runes...)."""
    return await _buscar(
        sessao, "exchange/current/overview", league=liga, type=tipo
    )