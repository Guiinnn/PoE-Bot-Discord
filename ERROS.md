# Erros

## 001 - Itens apareciam com o código no lugar do nome
- **Data / tarefa / tipo:** 2027-01-01, tarefa 002, bug que já existia no primeiro commit.
- **O que houve:** em Currency, Fragmentos, Essences e Runas aparecia `mirror` em vez de `Mirror of Kalandra`, e a busca pelo nome completo não achava o item.
- **Mensagem exata:** nenhuma; a falha era silenciosa.
- **O que foi feito antes:** nada; foi a primeira tentativa de correção.
- **Como repetir:** no commit `41ad32a`, chamar `precos.top` com a categoria `Currency`.
- **Quem percebeu:** Líder, ao testar o ambiente na tarefa 001.
- **Causa:** `precos.py` lia os nomes de `core.items`, que só traz 3 moedas de referência. A lista completa fica em `items`.
- **Solução:** ler de `items` e registrar no log qualquer item sem nome.
- **Proteção criada:** 4 testes em `testes/teste_nomes.py`.
- **Situação:** corrigido, aguardando o aceite do usuário.
