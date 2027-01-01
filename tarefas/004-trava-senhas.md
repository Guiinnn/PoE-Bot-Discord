# 004 - Trava de senhas e primeiro envio ao GitHub

- **O que o usuário quer:** enviar o projeto ao GitHub com a trava de senhas, sem "Shell" aparecer nas linguagens do projeto.
- **Como deve ser:** trava copiada do Projeto-Ron, com mais duas regras para este bot: token do Discord e endereço de webhook do Discord. O `.gitattributes` pede ao GitHub para não contar os arquivos de shell.
- **O que não quer:** apagar ou enfraquecer a trava; enviar direto na `main`.
- **Como saber que deu certo:** `testes/testar-trava-senhas.sh` passa, com senhas falsas barradas; os commits reais passam pela trava; depois do merge, "Shell" não aparece na lista do GitHub.
- **Envio:** autorizado pelo usuário em 2027-01-01 ("suba"). O merge é do usuário.
