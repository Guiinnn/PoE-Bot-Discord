import time


class CacheTTL:
    """Cache simples em memória. Cada valor expira depois de um tempo (TTL).

    Em Go: um map[string]entrada protegido por sync.RWMutex.
    Aqui não precisa de trava porque o asyncio roda em uma única thread.
    """

    def __init__(self, ttl_segundos: int):
        self.ttl = ttl_segundos
        # chave -> (momento em que foi guardado, valor)
        self._dados = {}

    def obter(self, chave):
        """Devolve o valor guardado, ou None se não existe ou já expirou."""
        item = self._dados.get(chave)
        if item is None:
            return None
        guardado_em, valor = item
        # Se passou do TTL, apaga e trata como se não existisse
        if time.monotonic() - guardado_em > self.ttl:
            del self._dados[chave]
            return None
        return valor

    def guardar(self, chave, valor):
        """Guarda o valor junto com o momento atual."""
        self._dados[chave] = (time.monotonic(), valor)