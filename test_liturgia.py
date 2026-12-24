import unittest

from liturgia import dividir_texto, montar_embeds


class LiturgiaTests(unittest.TestCase):
    def test_divisao_preserva_texto(self):
        texto = ("Linha de teste.\n" * 600) + "fim"
        partes = list(dividir_texto(texto))
        self.assertEqual("".join(partes), texto)
        self.assertTrue(all(len(parte) <= 3800 for parte in partes))

    def test_campos_opcionais_e_extras(self):
        dados = {
            "data": "data de teste", "liturgia": "celebração de teste",
            "leituras": {
                "primeiraLeitura": [{"referencia": "referência", "texto": "texto"}],
                "salmo": [{"refrao": "refrão", "texto": "estrofes"}],
                "extras": [{"titulo": "Extra", "texto": "conteúdo"}],
            },
            "oracoes": {"coleta": "oração"},
        }
        embeds = montar_embeds(dados)
        titulos = [embed["title"] for embed in embeds]
        self.assertNotIn("Segunda Leitura", titulos)
        self.assertIn("Extra", titulos)
        self.assertIn("Oração da Coleta", titulos)
        self.assertTrue(any("refrão" in e["description"] for e in embeds))

    def test_limites(self):
        embeds = montar_embeds({"leituras": {"evangelho": [{"texto": "x" * 9000}]}})
        self.assertEqual("".join(e["description"] for e in embeds), "x" * 9000)
        self.assertTrue(all(len(e["description"]) <= 4096 for e in embeds))


if __name__ == "__main__":
    unittest.main()
