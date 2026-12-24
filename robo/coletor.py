
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from html.parser import HTMLParser
import re

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico"


class LeitorHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.textos = []

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)

        if tag == "a" and atributos.get("href"):
            self.links.append(atributos["href"])

    def handle_data(self, data):
        texto = data.strip()
        if texto:
            self.textos.append(texto)


def acessar_pagina(endereco):
    requisicao = Request(
        endereco,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urlopen(requisicao, timeout=30) as resposta:
        return resposta.read().decode("utf-8", errors="replace")


def consultar_robo():
    print("====================================")
    print(" ROBÔ LEITOR DE EDITAIS")
    print(" CARTÓRIOS MARANHÃO")
    print("====================================")

    try:
        html = acessar_pagina(URL)
        leitor = LeitorHTML()
        leitor.feed(html)

        edicoes = []

        for link in leitor.links:
            endereco = urljoin(URL, link)

            if re.search(
                r"/edital-eletronico/[a-f0-9-]{30,}",
                endereco,
                re.IGNORECASE
            ):
                if endereco not in edicoes:
                    edicoes.append(endereco)

        print("Edições encontradas:", len(edicoes))

        for numero, endereco in enumerate(edicoes, start=1):
            print("\n====================================")
            print("LENDO EDIÇÃO", numero)
            print("====================================")
            print("Endereço:", endereco)

            try:
                conteudo = acessar_pagina(endereco)

                pagina = LeitorHTML()
                pagina.feed(conteudo)

                texto = " ".join(pagina.textos)

                print("\nTEXTO IDENTIFICADO:")
                print(texto[:5000] if texto else "Nenhum texto identificado.")

                pdfs = []

                for link in pagina.links:
                    link_completo = urljoin(endereco, link)

                    if ".pdf" in link_completo.lower():
                        if link_completo not in pdfs:
                            pdfs.append(link_completo)

                print("\nPDFs encontrados:", len(pdfs))

                for pdf in pdfs:
                    print("PDF:", pdf)

            except Exception as erro:
                print("Erro ao ler esta edição:", erro)

        print("\n====================================")
        print("LEITURA CONCLUÍDA")
        print("====================================")

    except Exception as erro:
        print("Erro ao acessar o portal:", erro)


if __name__ == "__main__":
    consultar_robo()
