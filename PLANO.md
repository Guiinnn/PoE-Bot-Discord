# Plano do bot de PoE 2

## Objetivo
Um bot de Discord, para alguns servidores de conhecidos, que consulta preços, avisa quando um item passa de um valor e publica as notícias do PoE 2.

## Fora desta versão
- **Personagens:** a GGG não está aceitando novos aplicativos. Rever se reabrir.
- **Classes mais usadas:** o poe.ninja não libera esses dados para terceiros.
- **Todos os patches:** os hotfixes não aparecem na fonte permitida.
- Outras ligas além da principal, tradução, bot aberto ao público e serviços pagos.

## Como cada função deve ser

### Preços
- Só a liga principal do momento.
- Itens únicos de mesmo nome mostram a base ao lado: "Brain Rattler (Studded Greatclub)".

### Avisos de preço
- A pessoa escolhe "quando passar de" ou "quando cair abaixo de", com valor em Divine ou Chaos. Aviso em Chaos usa a cotação do momento.
- Chega no canal de avisos do servidor, marcando quem criou.
- Dispara uma vez e é encerrado.
- Qualquer membro cria, com limite de 10 ativos por pessoa em cada servidor. Cada um vê e apaga só os seus; um administrador pode apagar qualquer um.
- O bot confere os preços a cada 10 minutos.
- Quando a liga troca, os avisos da antiga são encerrados, com mensagem no canal.

### Notícias
- Fonte: anúncios oficiais do PoE 2 na Steam.
- Título, data e link, no idioma original, sem marcar ninguém.
- Não repete notícia.
- Na primeira vez que o canal é escolhido, não publica as anteriores. (Sugestão do Líder, a confirmar com o usuário.)

### Itens
- Botão no `/preco` que abre a página do item no poe2db.
- Nos únicos, mostra também os atributos, em inglês, com os dados do poe.ninja. **Condição:** confirmar antes as regras do poe.ninja; se não permitirem, fica só o botão.

### Funcionamento
- Um administrador escolhe o canal dos avisos e o das notícias, que podem ser o mesmo. Sem canal, a função fica desligada, e o bot explica como ligar.
- Dados em SQLite, num arquivo fora do GitHub. De pessoal, só o ID do Discord de quem cria avisos.
- Depois de ficar desligado, confere os preços do momento e publica no máximo 3 notícias perdidas. Avisos que teriam disparado nesse período se perdem.
- Toda falha do poe.ninja vai para o log. Após 1 hora sem preços, avisa no canal uma única vez, e de novo quando voltar.
- Contato informado ao poe.ninja: o endereço do projeto no GitHub.
- Só o usuário pode adicionar o bot a um servidor.
- Roda no computador do usuário. Onde hospedar fica para depois.

## Etapas
Uma por vez, cada uma com testes, QA e aceite do usuário.

| # | Etapa | Como saber que deu certo |
|---|---|---|
| 1 | Arrumar a base: base no nome dos únicos, contato, registro quando os preços vierem vazios, `__pycache__` fora do repositório | Nenhum par de itens diferentes aparece com o mesmo nome; um teste simula resposta vazia, e ela fica no log |
| 2 | Cadastro dos avisos: criar, listar, apagar, escolher o canal | Os avisos continuam depois de reiniciar, e ninguém apaga o de outra pessoa |
| 3 | Teste no Discord, com o `.env` criado pelo usuário | Os roteiros das tarefas 002 e 003 e os comandos da etapa 2 funcionam |
| 4 | Envio dos avisos | Com preço simulado, avisa uma vez só; a conferência não para depois de uma falha |
| 5 | Notícias | Ao escolher o canal, não publica as anteriores; ao voltar de uma parada, publica no máximo 3 perdidas, sem repetir |
| 6 | Descrição e botão dos itens | Uma amostra de cada categoria abre a página certa |
| 7 | Outros servidores, com revisão de segurança antes | Comandos não duplicam, e um servidor não vê os dados do outro |
| 8 | Preparar a mudança para outro computador ou servidor | O bot sobe do zero em outra pasta, com os avisos preservados |

Antes da etapa 7, recomenda-se a revisão de um programador experiente.

## Riscos
- O poe.ninja não garante que o serviço continue igual.
- Os preços não são instantâneos: segundo uma anotação no código, mudam cerca de uma vez por hora.
- Com o computador desligado, o bot para.

## O que só o usuário pode fazer
- Criar o aplicativo no Discord e o `.env`, com `DC_TOKEN` e `ID_SERVIDOR_TESTE`, até a etapa 3.
- Adicionar o bot aos servidores, o que exige permissão de gerenciar cada um.
- Autorizar instalações, gastos e hospedagem. Nenhuma etapa prevê biblioteca nova.

Fontes: `pesquisas/001-fontes-de-dados.md`.
