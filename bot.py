import asyncio
import os

import discord

from liturgia import montar_embeds, obter_liturgia


class LiturgiaBot(discord.Client):
    def __init__(self, channel_id):
        super().__init__(intents=discord.Intents.default())
        self.channel_id = channel_id
        self.publicado = False
        self.falhou = False

    async def on_ready(self):
        if self.publicado:
            return
        self.publicado = True
        try:
            dados = await asyncio.to_thread(obter_liturgia)
            embeds = montar_embeds(dados)
            if not embeds:
                raise RuntimeError("Nenhuma mensagem para publicar.")
            canal = await self.fetch_channel(self.channel_id)
            if not isinstance(canal, discord.TextChannel):
                raise RuntimeError("O destino precisa ser um canal de texto.")
            for item in embeds:
                mensagem = await canal.send(embed=discord.Embed.from_dict(item))
                print(f"Mensagem enviada: {item['title']} (ID {mensagem.id})", flush=True)
        except Exception as erro:
            self.falhou = True
            print(f"Falha na publicação ({type(erro).__name__}).", flush=True)
        finally:
            await self.close()


async def main():
    token = os.getenv("DISCORD_BOT_TOKEN")
    canal = os.getenv("DISCORD_CHANNEL_ID")
    if not token or not canal or not canal.isdigit():
        raise SystemExit("Configure DISCORD_BOT_TOKEN e DISCORD_CHANNEL_ID.")
    async with LiturgiaBot(int(canal)) as bot:
        await bot.start(token)
        if bot.falhou:
            raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
