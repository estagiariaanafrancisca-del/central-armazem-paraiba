
from playwright.sync_api import sync_playwright
from collections import Counter
import hashlib

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico/85f21b56-0011-4254-a34a-d0af727d2f49"

with sync_playwright() as p:
    navegador = p.chromium.launch(headless=True)
    pagina = navegador.new_page()

    pagina.goto(URL, wait_until="domcontentloaded", timeout=60000)
    pagina.wait_for_timeout(3000)

    publicacoes = pagina.locator(".texto-publicacao")
    total = publicacoes.count()

    digitais = []

    print("TOTAL DE BLOCOS ENCONTRADOS:", total)

    for i in range(total):
        elemento = publicacoes.nth(i)
        texto = elemento.inner_text().strip()
        identificador = hashlib.sha256(texto.encode()).hexdigest()[:12]
        digitais.append(identificador)

        pai = elemento.locator("xpath=..")
        avo = elemento.locator("xpath=../..")

        print(f"\nPUBLICAÇÃO {i + 1}")
        print("IDENTIFICADOR:", identificador)
        print("PAI:", pai.evaluate("(el) => el.tagName + ' ' + el.className"))
        print("AVÔ:", avo.evaluate("(el) => el.tagName + ' ' + el.className"))

    contagem = Counter(digitais)

    print("\nTOTAL DE BLOCOS:", total)
    print("TOTAL DE CONTEÚDOS DIFERENTES:", len(contagem))
    print("CONTEÚDOS REPETIDOS:", sum(1 for qtd in contagem.values() if qtd > 1))

    navegador.close()
