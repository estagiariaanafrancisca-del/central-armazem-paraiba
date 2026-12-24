
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = "https://dom.pmt.pi.gov.br/lista_diario.php"

def testar_diario_oficial():
    print("===================================")
    print(" TESTE - DIARIO OFICIAL DE TERESINA")
    print("===================================")

    try:
        resposta = requests.get(
            URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=(60, 90)
        )

        print("Status HTTP:", resposta.status_code)
        resposta.raise_for_status()

        soup = BeautifulSoup(resposta.text, "html.parser")

        links = []

        for link in soup.find_all("a", href=True):
            endereco = urljoin(URL, link["href"])

            if ".pdf" in endereco.lower():
                links.append(endereco)

        print("Página acessada com sucesso!")
        print("PDFs encontrados:", len(links))

        for numero, endereco in enumerate(links[:10], start=1):
            print(f"{numero}. {endereco}")

        if not links:
            print("Nenhum link direto de PDF encontrado.")
            print("Precisaremos analisar como o portal disponibiliza os documentos.")

    except requests.RequestException as erro:
        print("Erro ao consultar o Diário Oficial:")
        print(erro)

if __name__ == "__main__":
    testar_diario_oficial()
