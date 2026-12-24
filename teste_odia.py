
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = "https://portalodia.com/editais"

def testar_jornal_odia():
    print("===================================")
    print(" TESTE DE CONEXÃO - JORNAL O DIA")
    print("===================================")

    try:
        resposta = requests.get(
            URL,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=30
        )

        print("Status HTTP:", resposta.status_code)
        resposta.raise_for_status()

        soup = BeautifulSoup(resposta.text, "html.parser")

        links_pdf = []

        for link in soup.find_all("a", href=True):
            endereco = urljoin(URL, link["href"])

            if ".pdf" in endereco.lower():
                links_pdf.append(endereco)

        print("Página acessada com sucesso!")
        print("Links de PDF encontrados:", len(links_pdf))

        for numero, endereco in enumerate(links_pdf[:10], start=1):
            print(f"{numero}. {endereco}")

        if not links_pdf:
            print("Nenhum link direto de PDF encontrado.")
            print("Pode ser necessário analisar os links de cada edital.")

    except requests.RequestException as erro:
        print("Não foi possível acessar o portal.")
        print("Erro:", erro)

if __name__ == "__main__":
    testar_jornal_odia()
