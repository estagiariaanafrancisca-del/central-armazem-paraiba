
from playwright.sync_api import sync_playwright
import re
import json
import hashlib
from pathlib import Path
from collections import Counter

URL = "https://www.cartoriosmaranhao.com.br/edital-eletronico"

PASTA_DADOS = Path("dados_cartorios")
ARQUIVO_RESULTADO = PASTA_DADOS / "edicoes.json"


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


def extrair_data(texto):
    padrao = r"\b(\d{1,2}\s+de\s+[a-zç]+\s+de\s+\d{4})\b"
    resultado = re.search(padrao, texto, re.IGNORECASE)

    if resultado:
        return resultado.group(1)

    return "Não identificada"


def extrair_informacoes_edicao(texto):
    numero = re.search(
        r"Edição\s+(\d+)",
        texto,
        re.IGNORECASE
    )

    data = re.search(
        r"Data de Publicação:\s*(\d{2}/\d{2}/\d{4})",
        texto,
        re.IGNORECASE
    )

    total = re.search(
        r"Total de Publicações:\s*(\d+)",
        texto,
        re.IGNORECASE
    )

    return {
        "numero_edicao": numero.group(1) if numero else "Não identificado",
        "data_publicacao": data.group(1) if data else "Não identificada",
        "total_informado": int(total.group(1)) if total else None
    }


def coletar_publicacoes(pagina):
    elementos = pagina.locator(".texto-publicacao")
    total = elementos.count()

    publicacoes = []
    identificadores = []

    for i in range(total):
        texto_original = elementos.nth(i).inner_text().strip()

        identificador = hashlib.sha256(
            texto_original.encode("utf-8")
        ).hexdigest()[:12]

        identificadores.append(identificador)

        publicacoes.append({
            "numero": i + 1,
            "identificador": identificador,
            "cidade": "Não identificada",
            "data_mencionada": extrair_data(texto_original),
            "duplicado_na_edicao": False,
            "texto": mascarar_dados(texto_original)
        })

    contagem = Counter(identificadores)

    for publicacao in publicacoes:
        publicacao["duplicado_na_edicao"] = (
            contagem[publicacao["identificador"]] > 1
        )

    return publicacoes


def executar_robo():
    print("====================================")
    print(" ROBÔ COLETOR DE EDITAIS")
    print(" CARTÓRIOS MARANHÃO")
    print("====================================")

    resultados = []

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)

        pagina = navegador.new_page()
        pagina.set_default_timeout(30000)

        try:
            print("\nAcessando o portal...")

            pagina.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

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
                print(f"\nLENDO EDIÇÃO {numero}")

                try:
                    pagina.goto(
                        endereco,
                        wait_until="domcontentloaded",
                        timeout=60000
                    )

                    pagina.locator(".texto-publicacao").first.wait_for(
                        state="visible",
                        timeout=30000
                    )

                    pagina.wait_for_timeout(2000)

                    texto_pagina = pagina.locator("body").inner_text()

                    informacoes = extrair_informacoes_edicao(
                        texto_pagina
                    )

                    publicacoes = coletar_publicacoes(pagina)

                    duplicadas = sum(
                        1 for item in publicacoes
                        if item["duplicado_na_edicao"]
                    )

                    resultado = {
                        "endereco": endereco,
                        **informacoes,
                        "publicacoes_encontradas": len(publicacoes),
                        "publicacoes_duplicadas": duplicadas,
                        "conferencia_contagem": (
                            len(publicacoes) == informacoes["total_informado"]
                            if informacoes["total_informado"] is not None
                            else None
                        ),
                        "publicacoes": publicacoes
                    }

                    resultados.append(resultado)

                    print(
                        "Edição:",
                        informacoes["numero_edicao"]
                    )

                    print(
                        "Data:",
                        informacoes["data_publicacao"]
                    )

                    print(
                        "Total informado pelo portal:",
                        informacoes["total_informado"]
                    )

                    print(
                        "Publicações coletadas:",
                        len(publicacoes)
                    )

                    print(
                        "Publicações marcadas como repetidas:",
                        duplicadas
                    )

                    print(
                        "Contagem confere:",
                        resultado["conferencia_contagem"]
                    )

                except Exception:
                    print(
                        "Não foi possível coletar esta edição."
                    )

            PASTA_DADOS.mkdir(exist_ok=True)

            with open(
                ARQUIVO_RESULTADO,
                "w",
                encoding="utf-8"
            ) as arquivo:
                json.dump(
                    resultados,
                    arquivo,
                    ensure_ascii=False,
                    indent=2
                )

            print("\n====================================")
            print("COLETA FINALIZADA")
            print("Edições processadas:", len(resultados))
            print("Arquivo gerado:", ARQUIVO_RESULTADO)
            print("====================================")

        finally:
            navegador.close()


if __name__ == "__main__":
    executar_robo()
