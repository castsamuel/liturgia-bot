# Liturgia Diária para Discord

Webhook que consulta a API pública de Liturgia Diária e publica as leituras, orações e antífonas em embeds normais do Discord.

## Arquivos
- `liturgia.py`: consulta a API e monta as embeds.
- `Dockerfile`: ambiente de execução.
- `requirements.txt`: dependências (nenhuma dependência externa no momento).
- `.github/workflows/liturgia.yml`: execução diária pelo GitHub Actions.

## Configuração
1. Crie um webhook no canal desejado do Discord.
2. No GitHub, abra **Settings → Secrets and variables → Actions**.
3. Crie um secret chamado `DISCORD_WEBHOOK` com a URL do webhook.
4. Na aba **Actions**, execute manualmente o workflow **Liturgia Diária** para testar.

## Horário
O cron `0 11 * * *` corresponde a 08:00 no horário de Brasília (UTC-3).

## Fonte dos dados
API comunitária: https://liturgia.up.railway.app/v2/

A disponibilidade e a exatidão dos textos dependem da API de terceiros. O programa omite seções que não forem retornadas pela API.
