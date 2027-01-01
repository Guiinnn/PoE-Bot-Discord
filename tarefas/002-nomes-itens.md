# 002 - Mostrar o nome certo dos itens

- **O que o usuário quer:** ver o nome dos itens, e não o código (`mirror`).
- **Como deve ser:** em Currency, Fragmentos, Essences e Runas, `/preco`, `/top` e as sugestões usam o nome completo, e a busca acha por ele.
- **O que não quer:** mudança nos preços, nas outras categorias ou nos comandos.
- **Como saber que deu certo:** `testes/teste_nomes.py` falha antes da correção e passa depois; com dados reais, nenhum item das quatro categorias fica sem nome.
