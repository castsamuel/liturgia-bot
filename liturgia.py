import argparse
import json
import os
import time
import urllib.error
import urllib.request

API_URL = os.getenv("LITURGIA_API_URL", "https://liturgia.up.railway.app/v2/")
CORES = {
    "verde": 0x2E8B57, "vermelho": 0xB22222, "roxo": 0x663399,
    "rosa": 0xDB7093, "branco": 0xD8D8D8,
}


def dividir_texto(texto, limite=3800):
    """Divide sem descartar caracteres do texto original."""
    while len(texto) > limite:
        corte = texto.rfind("\n", 0, limite)
        if corte < limite // 2:
            corte = texto.rfind(" ", 0, limite)
        if corte < 1:
            corte = limite
        else:
            corte += 1
        yield texto[:corte]
        texto = texto[corte:]
    if texto:
        yield texto


def montar_embeds(dados):
    cor_nome = dados.get("cor") or ""
    cor = CORES.get(cor_nome.lower(), 0x8B0000)
    embeds = []

    def adicionar(titulo, texto):
        if not isinstance(texto, str) or not texto.strip():
            return
        partes = list(dividir_texto(texto))
        for numero, parte in enumerate(partes, 1):
            nome = f"{titulo} ({numero}/{len(partes)})" if len(partes) > 1 else titulo
            embeds.append({"title": nome[:256], "description": parte, "color": cor,
                           "footer": {"text": "Liturgia Diária | Igreja Católica"}})

    cabecalho = []
    if dados.get("liturgia"):
        cabecalho.append(f"**{dados['liturgia']}**")
    if dados.get("data"):
        cabecalho.append(f"> Data: {dados['data']}")
    if dados.get("tempoLiturgico"):
        cabecalho.append(f"> Tempo litúrgico: {dados['tempoLiturgico']}")
    if cor_nome:
        cabecalho.append(f"> Cor litúrgica: {cor_nome}")
    adicionar("Liturgia Diária", "\n".join(cabecalho))

    antifonas = dados.get("antifonas") or {}
    oracoes = dados.get("oracoes") or {}
    leituras = dados.get("leituras") or {}
    adicionar("Antífona de Entrada", antifonas.get("entrada"))
    for chave, titulo in (
        ("primeiraLeitura", "Primeira Leitura"),
        ("salmo", "Salmo Responsorial"),
        ("segundaLeitura", "Segunda Leitura"),
        ("evangelho", "Evangelho"),
    ):
        itens = leituras.get(chave) or []
        if isinstance(itens, dict):
            itens = [itens]
        for item in itens:
            if not isinstance(item, dict):
                continue
            partes = []
            for campo in ("titulo", "referencia"):
                if item.get(campo):
                    partes.append(f"*{item[campo]}*")
            if item.get("refrao"):
                partes.append(f"**R:** {item['refrao']}")
            if item.get("texto"):
                partes.append(item["texto"])
            adicionar(titulo, "\n\n".join(partes))
    adicionar("Oração da Coleta", oracoes.get("coleta"))
    adicionar("Oração sobre as Oferendas", oracoes.get("oferendas"))
    adicionar("Antífona da Comunhão", antifonas.get("comunhao"))
    adicionar("Oração depois da Comunhão", oracoes.get("comunhao"))
    for grupo in (leituras, oracoes):
        for extra in grupo.get("extras") or []:
            if isinstance(extra, dict):
                adicionar(extra.get("titulo") or "Liturgia", extra.get("texto"))
    return embeds


def obter_liturgia():
    with urllib.request.urlopen(API_URL, timeout=30) as resposta:
        dados = json.load(resposta)
    if not isinstance(dados, dict) or dados.get("erro") or not dados.get("leituras"):
        raise RuntimeError("A API não retornou leituras válidas.")
    return dados


def publicar(embeds, webhook):
    for embed in embeds:
        corpo = json.dumps({"embeds": [embed]}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(webhook, data=corpo, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resposta:
                print(f"Enviada: {embed['title']} (HTTP {resposta.status})", flush=True)
        except urllib.error.HTTPError as erro:
            raise RuntimeError(f"Discord respondeu com HTTP {erro.code}.") from None
        except (urllib.error.URLError, OSError):
            raise RuntimeError("Falha de conexão ao enviar mensagem ao Discord.") from None
        time.sleep(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Exibe a publicação sem enviar")
    args = parser.parse_args()
    embeds = montar_embeds(obter_liturgia())
    if args.preview:
        print(json.dumps({"embeds": embeds}, ensure_ascii=False, indent=2))
        return
    webhook = os.getenv("DISCORD_WEBHOOK")
    if not webhook:
        raise SystemExit("DISCORD_WEBHOOK não configurado.")
    publicar(embeds, webhook)


if __name__ == "__main__":
    main()
