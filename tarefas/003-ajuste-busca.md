# 003 - Ajustar a busca de preços

- **O que o usuário quer:** a moeda comum em primeiro na busca, e que um item sem preço não quebre os comandos.
- **Como deve ser:** vem primeiro o nome exato (ou apelido), depois os nomes que começam com o texto e, por fim, os demais; em cada grupo, do mais caro ao mais barato. Vale para `/preco` e para as sugestões. Item de câmbio sem preço fica fora da lista, como já ocorre com os únicos.
- **O que não quer:** mudança nos preços, no `/top` ou nos comandos.
- **Como saber que deu certo:** `testes/teste_busca.py` falha antes e passa depois; com dados reais, `caos` e `chaos` trazem Chaos Orb primeiro e a liga Hardcore não dá erro.

## Parecer do QA (2027-01-01): APROVADO
Os 11 testes passam. Com dados reais, `caos` e `chaos` trazem Chaos Orb primeiro, as 6 ligas não dão erro, e o `/top` e os preços da liga atual não mudaram.
Não verificado: uso dentro do Discord (falta o `.env`).

### Roteiro para o usuário, com o bot ligado
1. `/preco` em Currency, digitando `caos`: Chaos Orb é a primeira sugestão.
2. Enviar `caos` sem escolher a sugestão: Chaos Orb é a primeira linha da resposta.
3. `/top` em Currency: do mais caro ao mais barato, como antes.

### Observações do QA
- Com textos muito curtos (`a`, `orb`), itens caros podem sair da lista; digitar mais letras resolve.
- Item sem preço não fica no log. Se o poe.ninja mudar o nome do campo, as listas ficam vazias sem aviso.

## Decisão do usuário
Aceito em 2027-01-01. O teste no Discord fica para depois, por escolha do usuário.
