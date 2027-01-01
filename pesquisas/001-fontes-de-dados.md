# 001 - Fontes de dados para o bot

Consulta em 2027-01-01.

## Conclusão
| Função | Situação | Fonte |
|---|---|---|
| Preços e avisos | Viável | https://poe.ninja/docs/api |
| Notícias | Viável, sem chave. PoE 2 é o appid 2694490; filtrar por `steam_community_announcements` | https://partner.steamgames.com/doc/webapi/ISteamNews |
| Patches | Parcial: nenhum dos 30 anúncios mais recentes estava identificado como patch ou hotfix | https://store.steampowered.com/feeds/news/app/2694490/ |
| Personagens | Inviável hoje: a API existe, mas não há novos registros | https://www.pathofexile.com/developer/docs |
| Classes mais usadas | Inviável hoje: API interna do poe.ninja | https://poe.ninja/docs/api |

## Conferido direto no poe.ninja
- 295 nomes de itens únicos se repetem com preços diferentes. O que os separa é `baseType`, e `detailsId` é único em cada categoria.
- A resposta dos únicos traz os atributos do item (`implicitModifiers`, `explicitModifiers` e outros).

## Opções descartadas
- **Ler o fórum da GGG por programa:** os termos proíbem ferramentas de extração (https://www.pathofexile.com/legal/terms-of-use-and-privacy-policy, cláusula 7.6).
- **RSS do site da GGG:** hoje só traz PoE 1 e assuntos comuns aos dois jogos.
- **Textos do RePoE:** os dados são da GGG e seguem os termos dela.
- **Usar só o Exile Bot (https://discordbotlist.com/bots/exile-bot):** cobre preços, notícias e itens, mas a página não cita avisos de preço.
- **JSON e PostgreSQL para os dados:** o primeiro corrompe mais fácil; o segundo exige manter um servidor.

## Não confirmado
- As regras do poe.ninja vieram de um resumo de busca, porque a página recusou o acesso direto (erro 403). **Conferir antes da etapa 6.**
- Um repositório de terceiros cita limite de 12 consultas a cada 5 minutos no poe.ninja. **Conferir antes da etapa 4.**
- A política de desenvolvedores do Discord também recusou o acesso. **Conferir antes da etapa 7.**
