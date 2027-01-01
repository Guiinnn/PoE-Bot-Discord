# 002 - Mostrar o nome certo dos itens

- **O que o usuário quer:** ver o nome dos itens, e não o código (`mirror`).
- **Como deve ser:** em Currency, Fragmentos, Essences e Runas, `/preco`, `/top` e as sugestões usam o nome completo, e a busca acha por ele.
- **O que não quer:** mudança nos preços, nas outras categorias ou nos comandos.
- **Como saber que deu certo:** `testes/teste_nomes.py` falha antes da correção e passa depois; com dados reais, nenhum item das quatro categorias fica sem nome.

## Parecer do QA (2027-01-01): APROVADO
Os 4 testes passam agora e falham com o código antigo. Com dados reais, 313 itens conferidos: nenhum sem nome e preços iguais.
Não verificado: uso dentro do Discord (falta o `.env`).

### Roteiro para o usuário, com o bot ligado
1. `/top` em Currency: aparece "Mirror of Kalandra", não "mirror".
2. `/preco` em Currency, digitando "kalandra": a sugestão é "Mirror of Kalandra".
3. `/top` em Fragmentos, Essences e Runas: nomes, não códigos.
4. `/top` em Armas únicas: igual a antes.

### Encontrado pelo QA, fora desta tarefa
- `caos` e `exaltada` agora trazem também as versões Greater e Perfect, com a moeda comum por último.
- Item de câmbio sem preço causa `KeyError('primaryValue')` (visto na liga Hardcore, que o bot não usa hoje).

## Decisão do usuário
Aceito em 2027-01-01.
