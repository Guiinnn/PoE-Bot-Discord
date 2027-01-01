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
- **Situação:** resolvido; aceito em 2027-01-01.

## 002 - Item de câmbio sem preço quebrava os comandos
- **Data / tarefa / tipo:** 2027-01-01, tarefa 003, bug que já existia no primeiro commit.
- **O que houve:** se o poe.ninja manda um item de câmbio sem preço, a consulta falha e o usuário vê só "Ocorreu um erro inesperado".
- **Mensagem exata:** `KeyError: 'primaryValue'`.
- **O que foi feito antes:** nada; foi a primeira tentativa de correção.
- **Como repetir:** no commit `41ad32a`, chamar `precos.top` com a liga `Hardcore` e a categoria `Currency`.
- **Quem percebeu:** QA, na tarefa 002.
- **Causa:** `carregar` e `divine_por_chaos` supunham que todo item de câmbio tem preço.
- **Solução:** deixar fora da lista o item sem preço, como já ocorria com os únicos.
- **Proteção criada:** `test_item_sem_preco_fica_fora_sem_quebrar` e `test_chaos_sem_preco_mostra_valor_em_divine`, em `testes/teste_busca.py`.
- **Situação:** corrigido, aguardando o aceite do usuário.
