import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# 1. DISFARCE PARA O CHROME
options = webdriver.ChromeOptions()
# Remove a mensagem "O Chrome está sendo controlado por um software de teste"
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)
# Diz ao site que você é um usuário real (User-Agent)
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")

servico = Service(ChromeDriverManager().install())
navegador = webdriver.Chrome(service=servico, options=options)

# 2. ACESSO
navegador.get("https://www.olx.com.br/imoveis/estado-sp/sao-paulo-e-regiao")
time.sleep(10)  # Tempo para você resolver um captcha se aparecer
navegador.execute_script("window.scrollTo(0, 2000);")
time.sleep(3)

# 3. CAPTURA DOS LINKS (Sua técnica que deu certo!)
links_anuncios = navegador.find_elements("css selector", "a[href*='/imoveis/']")

imoveis_lista = []

for item in links_anuncios:
    try:
        titulo = item.get_attribute("title")
        link = item.get_attribute("href")

        if titulo and len(titulo) > 5:
            imoveis_lista.append({"Título": titulo, "Link": link})
    except:
        continue

navegador.quit()

# 4. TRATAMENTO DE DADOS COM SEGURANÇA (Pandas)
if imoveis_lista:
    df = pd.DataFrame(imoveis_lista).drop_duplicates()

    # Tratamento que não quebra se o título for estranho
    # O str.split com expand=True cria colunas novas com segurança
    df[['Info_Principal', 'Bairro']] = df['Título'].str.split('-', n=1, expand=True)

    # Extração da metragem (Busca o número antes de 'm2')
    df['Metragem'] = df['Título'].str.extract(r'(\d+\s*m²)')

    df.to_excel("relatorio_olx_final.xlsx", index=False)
    print(f"🔥 Pronto! {len(df)} imóveis salvos sem erros.")
else:
    print("❌ Nada foi capturado. O site pode ter atualizado ou te bloqueado.")