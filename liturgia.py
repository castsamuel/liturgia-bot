import json
import os
import urllib.request
import urllib.error

API_URL = os.getenv("LITURGIA_API_URL", "https://liturgia.up.railway.app/v2/")
WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]

CORES = {
    "Verde": 0x2E8B57,
    "Vermelho": 0xB22222,
    "Roxo": 0x663399,
    "Rosa": 0xDB7093,
    "Branco": 0xD8D8D8,
}

def obter_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "LiturgiaDiariaDiscord/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def enviar_embed(titulo, descricao, cor):
    payload = {
        "embeds": [{
            "title": titulo[:256],
            "description": descricao[:4096],
            "color": cor,
            "footer": {"text": "Liturgia Diária | Igreja Católica"}
        }]
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        print(f"Embed enviada: {titulo} (HTTP {response.status})")

def dividir_texto(texto, limite=3800):
    """Divide texto em blocos sem cortar palavras quando possível."""
    partes = []
    texto = texto.strip()
    while len(texto) > limite:
        corte = texto.rfind("\n", 0, limite)
        if corte < limite // 2:
            corte = texto.rfind(" ", 0, limite)
        if corte < 1:
            corte = limite
        partes.append(texto[:corte].strip())
        texto = texto[corte:].strip()
    if texto:
        partes.append(texto)
    return partes

def enviar_secao(titulo, texto, cor):
    if not texto or not str(texto).strip():
        return
    for indice, parte in enumerate(dividir_texto(str(texto))):
        sufixo = f" ({indice + 1})" if len(dividir_texto(str(texto))) > 1 else ""
        enviar_embed(titulo + sufixo, parte, cor)

def formatar_leitura(rotulo, item):
    linhas = [f"> **{rotulo}**"]
    titulo = item.get("titulo")
    referencia = item.get("referencia")
    refrao = item.get("refrao")
    texto = item.get("texto", "")

    if titulo:
        linhas.append(f"> *{titulo}*")
    if referencia:
        linhas.append(f"> {referencia}")
    linhas.append("")
    if refrao:
        linhas.append(f"**R:** {refrao}")
        linhas.append("")
    if texto:
        linhas.append(texto.strip())
    return "\n".join(linhas).strip()

def lista_de_leituras(valor):
    if isinstance(valor, list):
        return valor
    if isinstance(valor, dict):
        return [valor]
    return []

def main():
    liturgia = obter_json(API_URL)

    if "erro" in liturgia:
        raise RuntimeError(liturgia["erro"])

    data = liturgia.get("data", "Data não informada")
    celebracao = liturgia.get("liturgia", "Celebração não informada")
    cor_nome = liturgia.get("cor", "Branco")
    cor = CORES.get(cor_nome, 0x8B0000)

    cabecalho = (
        f"**{celebracao}**\n"
        f"> Data: {data}\n"
        f"> Cor litúrgica: {cor_nome}"
    )
    enviar_embed(f"LITURGIA DIÁRIA | {data}", cabecalho, cor)

    leituras = liturgia.get("leituras", {})
    secoes = [
        ("primeiraLeitura", "Primeira Leitura"),
        ("salmo", "Salmo Responsorial"),
        ("segundaLeitura", "Segunda Leitura"),
        ("evangelho", "Evangelho"),
    ]

    for chave, rotulo in secoes:
        for item in lista_de_leituras(leituras.get(chave)):
            enviar_secao(rotulo, formatar_leitura(rotulo, item), cor)

    oracoes = liturgia.get("oracoes", {})
    antifonas = liturgia.get("antifonas", {})

    secoes_finais = [
        ("Oração da Coleta", oracoes.get("coleta")),
        ("Antífona de Entrada", antifonas.get("entrada")),
        ("Oração sobre as Oferendas", oracoes.get("oferendas")),
        ("Antífona da Comunhão", antifonas.get("comunhao")),
        ("Oração depois da Comunhão", oracoes.get("comunhao")),
    ]

    for titulo, texto in secoes_finais:
        enviar_secao(titulo, texto, cor)

    # Orações extras só são publicadas quando a API as disponibiliza.
    extras = oracoes.get("extras", [])
    for extra in extras:
        if isinstance(extra, dict):
            titulo = extra.get("titulo", "Oração")
            texto = extra.get("texto", "")
            enviar_secao(titulo, texto, cor)

if __name__ == "__main__":
    main()
