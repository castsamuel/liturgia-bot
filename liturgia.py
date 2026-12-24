
import json
import os
import urllib.request

API = "https://liturgia.up.railway.app/v2/"
WEBHOOK = os.environ["DISCORD_WEBHOOK"]

def buscar_liturgia():
    with urllib.request.urlopen(API, timeout=30) as resposta:
        return json.loads(resposta.read().decode("utf-8"))

def enviar_embed(titulo, descricao, cor=0x8B0000):
    payload = {
        "embeds": [{
            "title": titulo,
            "description": descricao,
            "color": cor,
            "footer": {
                "text": "Liturgia Diária | Igreja Católica"
            }
        }]
    }

    dados = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(
        WEBHOOK,
        data=dados,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(req) as resposta:
        return resposta.status

liturgia = buscar_liturgia()

data = liturgia.get("data", "Data não informada")
celebracao = liturgia.get("liturgia", "Celebração não informada")
cor = liturgia.get("cor", "Não informada")

descricao = (
    f"**Celebração:** {celebracao}\n"
    f"**Cor litúrgica:** {cor}\n\n"
    "Liturgia do dia."
)

enviar_embed(
    f"LITURGIA DIÁRIA | {data}",
    descricao
)
