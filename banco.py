import sqlite3
from typing import NamedTuple

LIMITE_POR_PESSOA = 10

ESQUEMA = """
CREATE TABLE IF NOT EXISTS avisos (
    -- AUTOINCREMENT: o número de um aviso apagado não volta a ser usado
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    servidor INTEGER NOT NULL,
    usuario INTEGER NOT NULL,
    liga TEXT NOT NULL,
    categoria TEXT NOT NULL,
    item_id TEXT NOT NULL,
    item_nome TEXT NOT NULL,
    condicao TEXT NOT NULL CHECK (condicao IN ('acima', 'abaixo')),
    valor REAL NOT NULL CHECK (valor > 0),
    moeda TEXT NOT NULL CHECK (moeda IN ('divine', 'chaos'))
);
CREATE INDEX IF NOT EXISTS avisos_por_pessoa ON avisos (servidor, usuario);
CREATE TABLE IF NOT EXISTS canais (
    servidor INTEGER NOT NULL,
    funcao TEXT NOT NULL,
    canal INTEGER NOT NULL,
    PRIMARY KEY (servidor, funcao)
);
"""


class Aviso(NamedTuple):
    id: int
    servidor: int
    usuario: int
    liga: str
    categoria: str
    # O nome mostrado pode mudar quando surge outra base; o id do poe.ninja não
    item_id: str
    item_nome: str
    condicao: str
    valor: float
    moeda: str


class LimiteAtingido(Exception):
    """A pessoa já tem o máximo de avisos neste servidor."""


class Banco:
    """Guarda os avisos e os canais escolhidos em um arquivo SQLite."""

    def __init__(self, caminho):
        self._conexao = sqlite3.connect(caminho)
        self._conexao.executescript(ESQUEMA)

    def fechar(self):
        self._conexao.close()

    def criar_aviso(
        self, *, servidor, usuario, liga, categoria, item_id, item_nome, condicao, valor, moeda
    ) -> int:
        """Guarda o aviso e devolve o número dele."""
        # "with" grava tudo ou nada
        with self._conexao:
            # Contar e gravar no mesmo comando impede passar do limite
            cursor = self._conexao.execute(
                "INSERT INTO avisos (servidor, usuario, liga, categoria, item_id, item_nome,"
                " condicao, valor, moeda) SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?"
                " WHERE (SELECT COUNT(*) FROM avisos WHERE servidor = ? AND usuario = ?) < ?",
                (servidor, usuario, liga, categoria, item_id, item_nome, condicao, valor, moeda,
                 servidor, usuario, LIMITE_POR_PESSOA),
            )
        if cursor.rowcount == 0:
            raise LimiteAtingido
        return cursor.lastrowid

    def listar_avisos(self, servidor: int, usuario: int) -> list[Aviso]:
        linhas = self._conexao.execute(
            "SELECT id, servidor, usuario, liga, categoria, item_id, item_nome, condicao, valor,"
            " moeda FROM avisos WHERE servidor = ? AND usuario = ? ORDER BY id",
            (servidor, usuario),
        )
        return [Aviso(*linha) for linha in linhas]

    def apagar_aviso(self, servidor: int, numero: int, usuario: int | None) -> bool:
        """Apaga o aviso e diz se ele existia. usuario=None apaga o de qualquer pessoa do servidor."""
        with self._conexao:
            cursor = self._conexao.execute(
                "DELETE FROM avisos WHERE id = ? AND servidor = ? AND (? IS NULL OR usuario = ?)",
                (numero, servidor, usuario, usuario),
            )
        return cursor.rowcount > 0

    def definir_canal(self, servidor: int, funcao: str, canal: int):
        with self._conexao:
            self._conexao.execute(
                "INSERT INTO canais (servidor, funcao, canal) VALUES (?, ?, ?)"
                " ON CONFLICT (servidor, funcao) DO UPDATE SET canal = excluded.canal",
                (servidor, funcao, canal),
            )

    def obter_canal(self, servidor: int, funcao: str) -> int | None:
        linha = self._conexao.execute(
            "SELECT canal FROM canais WHERE servidor = ? AND funcao = ?", (servidor, funcao)
        ).fetchone()
        return linha[0] if linha else None
