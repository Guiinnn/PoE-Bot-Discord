import logging
from collections import Counter
from typing import NamedTuple

import ninja

log = logging.getLogger("lumerius.precos")

# Categorias servidas pelo endpoint de câmbio (currency e similares)
CATEGORIAS_CAMBIO = {"Currency", "Fragments", "Essences", "Runes"}

# Opções que aparecem no menu do comando: (nome exibido, valor da API)
CATEGORIAS = [
    ("Currency", "Currency"),
    ("Fragmentos", "Fragments"),
    ("Essences", "Essences"),
    ("Runas", "Runes"),
    ("Armas únicas", "UniqueWeapons"),
    ("Armaduras únicas", "UniqueArmours"),
    ("Acessórios únicos", "UniqueAccessories"),
    ("Joias únicas", "UniqueJewels"),
]

# Apelidos: o que a pessoa digita em português -> parte do nome em inglês.
# Os exemplos abaixo são só ilustrativos: ajuste e complete com os nomes
# que você usa no jogo. Escreva tudo em minúsculas.
APELIDOS = {
    "divino": "divine orb",
    "caos": "chaos orb",
    "exaltada": "exalted orb",
}


def normalizar(texto: str) -> str:
    """Deixa o texto em minúsculas e troca apelidos pelo nome em inglês."""
    texto = texto.lower().strip()
    return APELIDOS.get(texto, texto)


class Item(NamedTuple):
    """Em Go: struct {ID, Nome string; Preco float64}."""

    id: str
    nome: str
    preco: float


async def carregar_itens(sessao, liga: str, categoria: str) -> list[Item]:
    """Devolve todos os itens de uma categoria, com o preço em Divine."""
    todos = []

    if categoria in CATEGORIAS_CAMBIO:
        cambio = await ninja.buscar_cambio(sessao, liga, categoria)
        # Dicionário id -> nome (equivale a um map[string]string em Go)
        # A lista completa fica em "items"; "core.items" só traz as moedas de referência
        nomes = {i["id"]: i["name"] for i in cambio["items"]}
        sem_nome = [l["id"] for l in cambio["lines"] if l["id"] not in nomes]
        if sem_nome:
            log.warning("Itens sem nome em %s: %s", categoria, sem_nome)
        for linha in cambio["lines"]:
            preco = linha.get("primaryValue")
            # O poe.ninja pode mandar um item sem preço (visto na liga Hardcore)
            if preco is None:
                continue
            nome = nomes.get(linha["id"], linha["id"])
            todos.append(Item(linha["id"], nome, preco))
    else:
        itens = await ninja.buscar_itens(sessao, liga, categoria)
        repeticoes = Counter((i["name"], i.get("variant")) for i in itens["lines"])
        for linha in itens["lines"]:
            preco = linha.get("primaryValue")
            if preco is None:
                continue
            nome = linha["name"]
            # Uniques com várias versões aparecem repetidos: mostra a variante
            if linha.get("variant"):
                nome += f" ({linha['variant']})"
            # O mesmo único existe em bases diferentes, cada uma com seu preço
            if repeticoes[linha["name"], linha.get("variant")] > 1:
                nome += f" ({linha['baseType']})"
            todos.append(Item(linha["detailsId"], nome, preco))

    return todos


async def carregar(sessao, liga: str, categoria: str):
    """Como carregar_itens, mas só com [(nome, preço em Divine)]."""
    return [(i.nome, i.preco) for i in await carregar_itens(sessao, liga, categoria)]


async def encontrar(sessao, liga: str, categoria: str, texto: str) -> Item | None:
    """O item com exatamente este nome (ou apelido)."""
    busca = normalizar(texto)
    for item in await carregar_itens(sessao, liga, categoria):
        if item.nome.lower() == busca:
            return item
    return None


def filtrar(todos, texto: str):
    """Itens cujo nome contém o texto.

    Ordem: nome exato, nomes que começam com o texto e os demais; em cada grupo,
    do mais caro ao mais barato.
    """
    busca = normalizar(texto)
    achados = [(n, p) for n, p in todos if busca in n.lower()]
    # Só pelo preço, "chaos" mostraria Perfect e Greater Chaos Orb antes da Chaos Orb comum
    achados.sort(
        key=lambda r: (r[0].lower() != busca, not r[0].lower().startswith(busca), -r[1])
    )
    return achados


async def procurar(sessao, liga: str, categoria: str, texto: str, limite: int = 5):
    """Procura itens pelo nome, na ordem definida em filtrar()."""
    todos = await carregar(sessao, liga, categoria)
    return filtrar(todos, texto)[:limite]


async def sugerir_nomes(sessao, liga: str, categoria: str, texto: str, limite: int = 25):
    """Nomes para o autocomplete (o Discord aceita no máximo 25 sugestões)."""
    todos = await carregar(sessao, liga, categoria)
    achados = filtrar(todos, texto)
    # dict.fromkeys remove nomes repetidos mantendo a ordem
    return list(dict.fromkeys(n for n, _ in achados))[:limite]


async def divine_por_chaos(sessao, liga: str):
    """Descobre quantas Divine vale 1 Chaos (usado para converter preços baixos)."""
    cambio = await ninja.buscar_cambio(sessao, liga, "Currency")
    for linha in cambio["lines"]:
        if linha["id"] == "chaos":
            return linha.get("primaryValue")
    return None


def formatar_preco(valor_divine: float, valor_chaos_em_divine) -> str:
    """Mostra em Divine se valer 1 ou mais; senão converte para Chaos."""
    if valor_divine >= 1 or not valor_chaos_em_divine:
        return f"{valor_divine:.2f} Divine"
    return f"{valor_divine / valor_chaos_em_divine:.1f} Chaos"

async def top(sessao, liga: str, categoria: str, quantidade: int = 10):
    """Devolve os itens mais caros de uma categoria: [(nome, preço em Divine)].

    Em Go: sort.Slice no slice de itens e depois fatiar com itens[:quantidade].
    """
    todos = await carregar(sessao, liga, categoria)
    # Ordena do mais caro para o mais barato
    todos.sort(key=lambda r: r[1], reverse=True)
    return todos[:quantidade]