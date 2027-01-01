# 007 - Cadastro dos avisos de preço (etapa 2 do plano)

- **O que o usuário quer:** criar, listar e apagar avisos de preço, e escolher o canal onde eles chegam.
- **Como deve ser:**
  - `/aviso criar`: categoria, item, "quando passar de" ou "quando cair abaixo de", valor e moeda (Divine ou Chaos);
  - `/aviso listar` e `/aviso apagar`: cada um vê e apaga só os seus; um administrador pode ver os de um membro e apagar qualquer um do servidor;
  - `/canal avisos`: só administrador. Sem canal escolhido, criar aviso é recusado, com explicação de como ligar;
  - limite de 10 avisos ativos por pessoa em cada servidor;
  - dados em SQLite, num arquivo fora do GitHub, só com o ID do Discord de quem criou.
- **O que não quer:** envio dos avisos agora (etapa 4); mudança em `/preco` e `/top`.
- **Como saber que deu certo:** os testes de `testes/teste_avisos.py` passam; os avisos continuam depois de reabrir o banco; ninguém apaga o de outra pessoa nem o de outro servidor.

## Escolhas do Líder, para o usuário confirmar
- Aviso cuja condição já é verdadeira na hora de criar é recusado, mostrando o preço atual.
- As respostas destes comandos só aparecem para quem os usou.

## Parecer do QA (2027-01-01): APROVADO, com revisão de segurança
Os 28 testes passam. Ninguém vê nem apaga avisos de outra pessoa ou servidor, o limite resistiu a comandos simultâneos e textos maliciosos foram recusados. O valor arredondado (erro 005) foi corrigido e reconferido.
Observação leve: a faixa de 0,001 a 1.000.000 é conferida só pelo Discord.
Não verificado: uso dentro do Discord.

### Roteiro para a etapa 3
Precisa de uma conta de administrador (A), uma comum (B) e o bot ligado.
1. A, antes de escolher o canal: `/aviso criar` é recusado e cita `/canal avisos`.
2. B: `/canal avisos` não aparece ou é recusado.
3. A: `/canal avisos` num canal onde o bot não escreve é recusado; num canal normal, confirma.
4. B: `/aviso criar`, Armas únicas, "brain", escolher uma sugestão, "quando passar de", 1000, Divine. Mostra o número e o preço atual, e só B vê.
5. B: o mesmo com "quando cair abaixo de" 1000 diz que já é verdade.
6. Valores 0 e 2000000: o Discord não deixa enviar.
7. B: listar e apagar avisos de A é recusado.
8. A: listar os avisos de B e apagar um funciona.
9. Desligar e ligar o bot: `/aviso listar` mostra os mesmos avisos.
10. B: o 11º aviso é recusado; depois de apagar um, aceita outro.
11. `/preco` e `/top` respondem como antes, para todos.

## Decisão do usuário
Aceito em 2027-01-01, com as duas escolhas do Líder. Envio autorizado.
