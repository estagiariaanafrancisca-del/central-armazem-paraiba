
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from html.parser import HTMLParser

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico"


class LeitorHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.titulo = False
        self.texto_titulo = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.titulo = True

        if tag == "a":
            atributos = dict(attrs)
            href = atributos.get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag == "title":
            self.titulo = False

    def handle_data(self, data):
        if self.titulo:
            self.texto_titulo += data


def consultar_portal():
    print("====================================")
    print(" ROBÔ COLETOR DE EDITAIS")
    print(" CARTÓRIOS MARANHÃO")
    print("====================================")

    try:
        requisicao = Request(
            URL,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        with urlopen(requisicao, timeout=30) as resposta:
            html = resposta.read().decode("utf-8", errors="replace")

            print("Acesso ao portal: SUCESSO")
            print("Código HTTP:", resposta.status)

        leitor = LeitorHTML()
        leitor.feed(html)

        print("Título da página:", leitor.texto_titulo.strip())

        encontrados = []

        for link in leitor.links:
            link_completo = urljoin(URL, link)

            if any(palavra in link_completo.lower()
                   for palavra in ["edital", "edicao", "edição", ".pdf"]):
                if link_completo not in encontrados:
                    encontrados.append(link_completo)

        print("\nLinks relacionados a editais e PDFs:")

        if encontrados:
            for link in encontrados:
                print("-", link)
        else:
            print("Nenhum link identificado nesta primeira consulta.")

        print("\nTeste concluído.")

    except Exception as erro:
        print("Não foi possível consultar o portal.")
        print("Detalhes do erro:", erro)


if __name__ == "__main__":
    consultar_portal()
