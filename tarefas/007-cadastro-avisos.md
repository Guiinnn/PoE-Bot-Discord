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
