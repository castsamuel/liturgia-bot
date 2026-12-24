# Liturgia Diária para Discord

O bot consulta a API Liturgia e publica as leituras e orações em embeds no canal de texto escolhido.

## Execução

O programa `bot.py` conecta ao Discord, envia as mensagens e encerra. O GitHub Actions executa o contêiner diariamente às 08h de Brasília, pelo cron UTC `0 11 * * *`. Execuções agendadas podem sofrer atrasos no GitHub.

O programa espera `DISCORD_BOT_TOKEN` e `DISCORD_CHANNEL_ID` no ambiente. O workflow usa um segredo para o primeiro e uma variável para o segundo. O bot precisa estar autorizado a publicar no canal. O envio é registrado com o ID de cada mensagem.

Para testar a montagem sem publicar, execute `python liturgia.py --preview`. Os testes locais são executados com `python -m unittest`.

## Arquivos

- `liturgia.py` consulta a API e organiza os textos.
- `bot.py` publica as embeds pelo bot.
- `Dockerfile` prepara a execução.
- `.github/workflows/liturgia.yml` agenda a publicação.

Fonte dos dados https://liturgia.up.railway.app/v2/

O programa omite partes ausentes na resposta da API.
