# 006 - Arrumar a base (etapa 1 do plano)

- **O que o usuário quer:** a base em ordem antes dos avisos de preço.
- **Como deve ser:**
  - itens únicos de mesmo nome mostram a base: "Brain Rattler (Studded Greatclub)"; nomes que não se repetem ficam como estão;
  - o contato informado ao poe.ninja é o endereço do projeto no GitHub;
  - uma resposta sem nenhum preço fica registrada no log, uma vez por consulta ao site;
  - `__pycache__` sai do repositório e passa a ser ignorado.
- **O que não quer:** mudança nos preços ou nos comandos.
- **Como saber que deu certo:** `testes/teste_base.py` falha antes e passa depois; com dados reais, nenhum par de itens tem o mesmo nome; o Git não lista `__pycache__`.

## Parecer do QA (2027-01-01): APROVADO
Os 15 testes passam. Nas 8 categorias, nenhum nome se repete, e preços, ordem e quantidade de itens são iguais aos de antes. `__pycache__` saiu do Git.
Não verificado: os comandos dentro do Discord, que ficam para a etapa 3.

## Decisão do usuário
Aceito em 2027-01-01. Envio autorizado.
