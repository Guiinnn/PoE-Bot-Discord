# 001 - Preparar o ambiente do bot

- **O que o usuário quer:** ter o bot pronto para rodar neste computador.
- **Como deve ser:** bibliotecas `discord.py`, `aiohttp` e `python-dotenv` instaladas em `.venv`, com as versões em `requirements.txt`.
- **O que não quer:** `.venv` ou senhas no GitHub; mudança no que o bot faz.
- **Como saber que deu certo:** as bibliotecas são importadas sem erro, `pip check` não acusa conflito, os scripts de `testes/` consultam o poe.ninja e o Git ignora `.venv` e `.env`.
- **Fora desta tarefa:** ligar o bot no Discord, que depende do `.env` criado pelo usuário.
