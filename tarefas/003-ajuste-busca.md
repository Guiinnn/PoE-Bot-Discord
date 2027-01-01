# 003 - Ajustar a busca de preços

- **O que o usuário quer:** a moeda comum em primeiro na busca, e que um item sem preço não quebre os comandos.
- **Como deve ser:** vem primeiro o nome exato (ou apelido), depois os nomes que começam com o texto e, por fim, os demais; em cada grupo, do mais caro ao mais barato. Vale para `/preco` e para as sugestões. Item de câmbio sem preço fica fora da lista, como já ocorre com os únicos.
- **O que não quer:** mudança nos preços, no `/top` ou nos comandos.
- **Como saber que deu certo:** `testes/teste_busca.py` falha antes e passa depois; com dados reais, `caos` e `chaos` trazem Chaos Orb primeiro e a liga Hardcore não dá erro.
