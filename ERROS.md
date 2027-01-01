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
- **Situação:** resolvido; aceito em 2027-01-01.

## 003 - Plano com regra que o usuário não decidiu
- **Data / tarefa / tipo:** 2027-01-01, tarefa 005, reprovação do QA.
- **O que houve:** `PLANO.md` trazia como decidida a regra de não publicar notícias antigas, e `DECISOES.md` não registrava o corte dos patches.
- **Mensagem exata:** "Há uma regra que não está nas 23 respostas."
- **O que foi feito antes:** primeira versão do plano.
- **Como repetir:** ler `PLANO.md` e `DECISOES.md` no commit `7a29126`.
- **Quem percebeu:** QA.
- **Causa:** a regra veio da proposta do planejador e não foi perguntada ao usuário.
- **Solução:** marcar a regra como sugestão a confirmar e registrar o corte.
- **Proteção criada:** sem teste automático, por ser texto; o QA compara o plano com as respostas do usuário.
- **Situação:** resolvido; o QA aprovou na segunda conferência e o usuário aceitou a regra em 2027-01-01.

## 004 - Itens únicos diferentes apareciam com o mesmo nome
- **Data / tarefa / tipo:** 2027-01-01, tarefa 006, bug que já existia no primeiro commit.
- **O que houve:** 295 nomes de únicos se repetiam com preços diferentes, e `/preco` e `/top` não mostravam a diferença.
- **Mensagem exata:** nenhuma; a falha era silenciosa.
- **O que foi feito antes:** nada; foi a primeira tentativa de correção.
- **Como repetir:** no commit `41ad32a`, chamar `precos.procurar` com a categoria `UniqueWeapons` e o texto "brain rattler".
- **Quem percebeu:** Líder, ao montar o plano.
- **Causa:** `precos.py` usava só o nome, e o mesmo único existe em bases diferentes.
- **Solução:** mostrar a base ao lado quando o nome se repete.
- **Proteção criada:** `test_mostra_a_base_so_quando_o_nome_se_repete`, em `testes/teste_base.py`.
- **Situação:** resolvido; aceito em 2027-01-01.

## 005 - Aviso mostrava um valor diferente do guardado
- **Data / tarefa / tipo:** 2027-01-01, tarefa 007, bug achado antes da entrega.
- **O que houve:** um aviso de 9.9999 aparecia como "10", e um de 0.0014, como "0.001".
- **Mensagem exata:** nenhuma; a falha era silenciosa.
- **O que foi feito antes:** nada; foi a primeira tentativa de correção.
- **Como repetir:** no commit `916a20f`, chamar `formatar_valor(9.9999)`.
- **Quem percebeu:** QA.
- **Causa:** a exibição arredondava para 3 casas.
- **Solução:** mostrar o valor exato.
- **Proteção criada:** `test_mostra_o_valor_sem_arredondar`, em `testes/teste_avisos.py`.
- **Situação:** corrigido, aguardando o aceite do usuário.
