# 001 - Preparar o ambiente do bot

- **O que o usuário quer:** ter o bot pronto para rodar neste computador.
- **Como deve ser:** bibliotecas `discord.py`, `aiohttp` e `python-dotenv` instaladas em `.venv`, com as versões em `requirements.txt`.
- **O que não quer:** `.venv` ou senhas no GitHub; mudança no que o bot faz.
- **Como saber que deu certo:** as bibliotecas são importadas sem erro, `pip check` não acusa conflito, os scripts de `testes/` consultam o poe.ninja e o Git ignora `.venv` e `.env`.
- **Fora desta tarefa:** ligar o bot no Discord, que depende do `.env` criado pelo usuário.

## Parecer do QA (2027-01-01): APROVADO
Bibliotecas, `pip check`, importações e os dois scripts de `testes/` conferidos. Nenhum código do bot mudou.
Não verificado: bot ligado no Discord (falta o `.env`) e instalação do zero pelo `requirements.txt`.

## Decisão do usuário
Aceito em 2027-01-01.

## Encontrado durante a tarefa, para a próxima
Em Currency, Fragmentos, Essences e Runas os nomes saem como códigos (`mirror`). `precos.py` lê os nomes de `core.items`, que traz só 3 itens; a lista completa está em `items`, na raiz da resposta.
