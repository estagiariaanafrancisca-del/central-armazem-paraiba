
from playwright.sync_api import sync_playwright
import re
import json

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico"


def mascarar_dados(texto):
    texto = re.sub(
        r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
        "***.***.***-**",
        texto
    )

    texto = re.sub(
        r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b",
        "**.***.***/****-**",
        texto
    )

    return texto


def extrair_cidade(texto):
    padrao = (
        r"(?:Município de|cidade de)\s+"
        r"([A-ZÀ-Ú][A-Za-zÀ-ÿ' -]+?)"
        r"(?:-MA|/MA|,\s*CEP)"
    )

    resultado = re.search(padrao, texto, re.IGNORECASE)

    if resultado:
        return resultado.group(1).strip()

    return "Não identificada"


def extrair_data(texto):
    padrao = (
        r"\b(\d{1,2}\s+de\s+[a-zç]+\s+de\s+\d{4})\b"
    )

    resultado = re.search(padrao, texto, re.IGNORECASE)

    if resultado:
        return resultado.group(1)

    return "Não identificada"


def organizar_publicacoes(texto):
    linhas = [
        linha.strip()
        for linha in texto.splitlines()
        if linha.strip()
    ]

    publicacoes = []

    for i, linha in enumerate(linhas):

        if not re.match(r"^EDITAL\b", linha, re.IGNORECASE):
            continue

        contexto = linhas[max(0, i - 3):i]

        atribuicao = contexto[-3] if len(contexto) >= 3 else "Não identificada"
        tipo = contexto[-2] if len(contexto) >= 2 else "Não identificado"
        cartorio = contexto[-1] if len(contexto) >= 1 else "Não identificado"

        conteudo = []

        for proxima in linhas[i:]:

            if proxima.lower() in ["dados:", "partes:"]:
                break

            conteudo.append(proxima)

        texto_edital = " ".join(conteudo)

        publicacoes.append({
            "atribuicao": atribuicao,
            "tipo_edital": tipo,
            "cartorio": cartorio,
            "cidade": extrair_cidade(texto_edital),
            "data_mencionada": extrair_data(texto_edital),
            "texto": mascarar_dados(texto_edital)
        })

    return publicacoes


def executar_robo():

    print("====================================")
    print(" ROBÔ COLETOR DE EDITAIS")
    print(" CARTÓRIOS MARANHÃO")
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

            print("Edições encontradas:", len(edicoes))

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

                    texto = pagina.locator("body").inner_text()

                    numero_edicao = re.search(
                        r"Edição\s+(\d+)",
                        texto,
                        re.IGNORECASE
                    )

                    data_publicacao = re.search(
                        r"Data de Publicação:\s*(\d{2}/\d{2}/\d{4})",
                        texto,
                        re.IGNORECASE
                    )

                    total = re.search(
                        r"Total de Publicações:\s*(\d+)",
                        texto,
                        re.IGNORECASE
                    )

                    publicacoes = organizar_publicacoes(texto)

                    resultado = {
                        "numero_edicao": (
                            numero_edicao.group(1)
                            if numero_edicao else "Não identificado"
                        ),
                        "data_publicacao": (
                            data_publicacao.group(1)
                            if data_publicacao else "Não identificada"
                        ),
                        "total_informado": (
                            total.group(1)
                            if total else "Não identificado"
                        ),
                        "publicacoes_encontradas": len(publicacoes),
                        "publicacoes": publicacoes
                    }

                    print(json.dumps(
                        resultado,
                        ensure_ascii=False,
                        indent=2
                    ))

                except Exception as erro:

                    print("Erro nesta edição:", erro)

            print("\n====================================")
            print("TESTE FINALIZADO")
            print("====================================")

        finally:
            navegador.close()


if __name__ == "__main__":
    executar_robo()
