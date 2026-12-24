
from playwright.sync_api import sync_playwright
import re

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico/334a543c-3b37-416f-a9fe-8d76d7817061"

def limpar_texto(texto):
    texto = re.sub(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b', '[CPF]', texto)
    texto = re.sub(r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b', '[CNPJ]', texto)
    return texto

with sync_playwright() as p:
    navegador = p.chromium.launch(headless=True)
    pagina = navegador.new_page()
    pagina.goto(URL, wait_until="domcontentloaded", timeout=60000)

    pagina.wait_for_timeout(3000)

    elementos = pagina.locator("body *").filter(
        has_text=re.compile(r"^EDITAL\b", re.IGNORECASE)
    )

    vistos = set()
    encontrados = 0

    for i in range(min(elementos.count(), 100)):
        elemento = elementos.nth(i)

        try:
            texto = elemento.inner_text(timeout=2000).strip()
            if not texto or len(texto) > 3000:
                continue

            if texto in vistos:
                continue

            vistos.add(texto)
            encontrados += 1

            print(f"\n--- ELEMENTO {encontrados} ---")
            print("TAG:", elemento.evaluate("(el) => el.tagName"))
            print("CLASSE:", elemento.get_attribute("class"))
            print("ID:", elemento.get_attribute("id"))

            print("ESTRUTURA DOS ELEMENTOS PAI:")
            pais = elemento.evaluate("""
                el => {
                    let resultado = [];
                    let atual = el;
                    for (let i = 0; i < 4 && atual; i++) {
                        resultado.push({
                            tag: atual.tagName,
                            classe: atual.className?.toString().slice(0, 150),
                            id: atual.id
                        });
                        atual = atual.parentElement;
                    }
                    return resultado;
                }
            """)
            for pai in pais:
                print(pai)

            print("TEXTO:", limpar_texto(texto[:250]))

        except Exception:
            continue

    print("\nTotal de elementos inspecionados:", encontrados)
    navegador.close()
