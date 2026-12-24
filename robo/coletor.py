
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin
import re

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico"


def executar_robo():
    print("====================================")
    print(" ROBÔ COLETOR DE EDITAIS")
    print(" LEITURA COM NAVEGADOR")
    print("====================================")

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)

        pagina = navegador.new_page()
        pagina.set_default_timeout(30000)

        try:
            print("\nAcessando o portal...")

            pagina.goto(URL, wait_until="domcontentloaded")
            pagina.locator("body").wait_for()

            pagina.wait_for_timeout(5000)

            print("Portal aberto:", pagina.title())

            links = pagina.locator("a").evaluate_all(
                "(elementos) => elementos.map(a => a.href).filter(Boolean)"
            )

            edicoes = []

            for link in links:
                if re.search(
                    r"/edital-eletronico/[a-f0-9-]{30,}",
                    link,
                    re.IGNORECASE
                ):
                    if link not in edicoes:
                        edicoes.append(link)

            print("\nEdições encontradas:", len(edicoes))

            for numero, endereco in enumerate(edicoes, start=1):
                print("\n====================================")
                print("EDIÇÃO", numero)
                print("====================================")

                try:
                    pagina.goto(
                        endereco,
                        wait_until="domcontentloaded"
                    )

                    pagina.wait_for_timeout(4000)

                    print("Título:", pagina.title())

                    texto = pagina.locator("body").inner_text()

                    print("\nCONTEÚDO VISÍVEL:")
                    print(texto[:4000])

                    links_pdf = pagina.locator("a").evaluate_all(
                        """elementos => elementos.map(a => ({
                            texto: a.innerText,
                            endereco: a.href
                        }))"""
                    )

                    encontrados = []

                    for item in links_pdf:
                        link = item["endereco"]

                        if ".pdf" in link.lower():
                            encontrados.append(link)

                    print("\nPDFs encontrados:", len(encontrados))

                    for pdf in encontrados:
                        print("PDF:", pdf)

                except Exception as erro:
                    print("Erro nesta edição:", erro)

            print("\nTESTE FINALIZADO")

        finally:
            navegador.close()


if __name__ == "__main__":
    executar_robo()
