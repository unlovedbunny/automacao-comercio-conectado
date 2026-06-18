# -*- coding: utf-8 -*-
"""
Script CORRIGIDO para baixar imagens de saches e latas de racao pet.
Chrome VISIVEL para o usuario acompanhar o processo.

CORRECOES APLICADAS:
1. Seletor de links: usa 'a.poly-component__title' (confirmado funcional)
2. Imagens de produto: filtra por alt contendo 'Imagem' (galeria do ML)
3. URLs: usa sufixo -F (full) direto, sem conversao
4. Fallback seguro: pega a maior imagem mlstatic (> 300px)
5. Chrome VISIVEL para o usuario ver tudo
"""

import os
import re
import sys
import time
import requests
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# -------------------- CONFIGURACAO --------------------
DIRETORIO_DESTINO = r"C:\Users\dudin\OneDrive\Documentos\sachês"

# -------------------- LISTA DE PRODUTOS --------------------
# (nome_arquivo, query_ML)
PRODUTOS = [
    # -- Whiskas (Gatos) --
    ("Whiskas - Carne - Gato Adulto (Sache)",
     "sache whiskas carne gato adulto 85g"),
    ("Whiskas - Frango - Gato Adulto (Sache)",
     "sache whiskas frango gato adulto 85g"),
    ("Whiskas - Carne ao Molho - Gato Filhote (Sache)",
     "sache whiskas carne ao molho gato filhote 85g"),
    ("Whiskas - Frango ao Molho - Gato Filhote (Sache)",
     "sache whiskas frango ao molho gato filhote 85g"),

    # -- Pedigree (Cachorros) --
    ("Pedigree - Carne e Frango - Cao Filhote (Lata)",
     "lata pedigree carne frango filhote cachorro"),
    ("Pedigree - Frango Racas Pequenas - Cao Filhote (Sache)",
     "sache pedigree frango racas pequenas cachorro filhote"),
    ("Pedigree - Carne Racas Pequenas - Cao Adulto (Sache)",
     "sache pedigree carne racas pequenas cachorro adulto"),

    # -- Gran Plus Gourmet (Gatos) --
    ("Gran Plus Gourmet - Ovelha - Gato Adulto Castrado (Sache)",
     "sache gran plus gourmet ovelha gato castrado"),
    ("Gran Plus Gourmet - Carne - Gato Adulto Castrado (Sache)",
     "sache gran plus gourmet carne gato castrado"),
    ("Gran Plus Gourmet - Salmao - Gato Adulto Castrado (Sache)",
     "sache gran plus gourmet salmao gato castrado"),
    ("Gran Plus Gourmet - Frango - Gato Adulto Castrado (Sache)",
     "sache gran plus gourmet frango gato castrado"),

    # -- Champ (Cachorros) --
    ("Champ - Frango - Cao Filhote (Sache)",
     "sache champ frango cachorro filhote"),
    ("Champ - Frango - Cao Adulto (Sache)",
     "sache champ frango cachorro adulto"),
    ("Champ - Carne - Cao Adulto (Sache)",
     "sache champ carne cachorro adulto"),

    # -- Faro (Gatos e Cachorros) --
    ("Faro - Carne ao Molho - Gato Adulto (Sache)",
     "sache faro carne ao molho gato adulto"),
    ("Faro - Carne ao Molho - Gato Filhote (Sache)",
     "sache faro carne ao molho gato filhote"),
    ("Faro - Carne ao Molho - Cao Adulto (Sache)",
     "sache faro carne ao molho cachorro adulto"),
    ("Faro - Frango ao Molho - Cao Adulto (Sache)",
     "sache faro frango ao molho cachorro adulto"),

    # -- Kitekat (Gatos) --
    ("Kitekat - Carne - Gato Adulto (Sache)",
     "sache kitekat carne gato adulto"),
    ("Kitekat - Frango - Gato Adulto (Sache)",
     "sache kitekat frango gato adulto"),
    ("Kitekat - Peixe - Gato Adulto (Sache)",
     "sache kitekat peixe gato adulto"),

    # -- Friskies (Gatos) --
    ("Friskies - Carne - Gato Adulto (Sache)",
     "sache friskies carne gato adulto"),
    ("Friskies - Frango - Gato Adulto (Sache)",
     "sache friskies frango gato adulto"),
    ("Friskies - Peixe - Gato Adulto (Sache)",
     "sache friskies peixe gato adulto"),

    # -- Optimum (Gatos e Cachorros) --
    ("Optimum - Salmao - Gato Castrado (Sache)",
     "sache optimum salmao gato castrado"),
    ("Optimum - Frango - Gato Filhote (Sache)",
     "sache optimum frango gato filhote"),
    ("Optimum - Frango - Cao Adulto Racas Pequenas (Sache)",
     "sache optimum frango cachorro adulto racas pequenas"),
    ("Optimum - Frango - Cao Filhote Racas Pequenas (Sache)",
     "sache optimum frango cachorro filhote racas pequenas"),

    # -- Dog Chow (Cachorros) --
    ("Dog Chow - Carne e Arroz - Cao Adulto Minis e Pequenos (Sache)",
     "sache dog chow carne arroz cachorro adulto racas pequenas"),
]


def limpar_nome(nome):
    return re.sub(r'[<>:"/\\|?*]', '', nome).strip('. ')


def baixar_imagem(url, caminho):
    """Baixa imagem de uma URL."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.mercadolivre.com.br/',
    }
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code == 200 and len(resp.content) > 5000:
            with open(caminho, 'wb') as f:
                f.write(resp.content)
            return True
    except Exception as e:
        print(f"      Erro download: {e}")
    return False


def fechar_popups(driver):
    """Fecha popups comuns do ML (CEP, cookies)."""
    try:
        btn = driver.find_element(By.XPATH, "//button[contains(text(),'Entendi')]")
        btn.click()
        time.sleep(0.5)
    except:
        pass
    try:
        btn = driver.find_element(By.XPATH, "//button[contains(text(),'Aceitar')]")
        btn.click()
        time.sleep(0.5)
    except:
        pass


def extrair_imagem_pagina_produto(driver):
    """
    Na pagina do produto do ML, extrai a imagem principal da galeria.
    As imagens da galeria tem alt='Imagem X de Y de ...' e sao as maiores.
    """
    imgs = driver.find_elements(By.TAG_NAME, 'img')
    
    # Estrategia 1: Imagens da galeria (alt comeca com "Imagem")
    gallery_imgs = []
    for img in imgs:
        src = img.get_attribute('src') or ''
        alt = img.get_attribute('alt') or ''
        w = img.size.get('width', 0)
        h = img.size.get('height', 0)
        
        if alt.startswith('Imagem') and 'mlstatic' in src and w > 200:
            gallery_imgs.append({'src': src, 'alt': alt, 'w': w, 'h': h})
    
    if gallery_imgs:
        # Pega a maior imagem da galeria
        best = max(gallery_imgs, key=lambda x: x['w'] * x['h'])
        print(f"      [Galeria] {best['w']}x{best['h']} - {best['alt'][:50]}")
        return best['src']
    
    # Estrategia 2: Maior imagem mlstatic na pagina (> 300px)
    big_imgs = []
    for img in imgs:
        src = img.get_attribute('src') or ''
        w = img.size.get('width', 0)
        h = img.size.get('height', 0)
        
        if 'mlstatic' in src and src.startswith('http') and '.svg' not in src and w > 300:
            big_imgs.append({'src': src, 'w': w, 'h': h})
    
    if big_imgs:
        best = max(big_imgs, key=lambda x: x['w'] * x['h'])
        print(f"      [Grande] {best['w']}x{best['h']}")
        return best['src']
    
    return None


def buscar_produto(driver, nome_arquivo, query, diretorio):
    """Busca um produto no ML, entra na pagina e baixa a imagem."""
    nome_limpo = limpar_nome(nome_arquivo)
    
    # Verifica se ja existe
    existentes = list(Path(diretorio).glob(f"{nome_limpo}.*"))
    if existentes:
        print(f"   [PULAR] Ja existe: {existentes[0].name}")
        return True
    
    # 1. Busca no Mercado Livre
    search_url = f"https://lista.mercadolivre.com.br/{query.replace(' ', '-')}"
    print(f"   Buscando: {search_url[:80]}...")
    driver.get(search_url)
    time.sleep(3)
    
    fechar_popups(driver)
    
    # 2. Encontra resultados com seletor CORRETO
    results = driver.find_elements(By.CSS_SELECTOR, 'a.poly-component__title')
    
    if not results:
        print(f"   [!] Nenhum resultado no ML. Tentando Google Images...")
        return buscar_google_images(driver, nome_arquivo, query, diretorio)
    
    print(f"   {len(results)} resultados encontrados")
    
    # 3. Clica no primeiro resultado
    primeiro = results[0]
    titulo = primeiro.text[:60]
    print(f"   Entrando em: {titulo}...")
    
    try:
        primeiro.click()
    except:
        driver.execute_script("arguments[0].click();", primeiro)
    
    time.sleep(4)
    
    # 4. Extrai imagem da galeria do produto
    img_url = extrair_imagem_pagina_produto(driver)
    
    if not img_url:
        print(f"   [!] Sem imagem na pagina do produto. Tentando Google Images...")
        return buscar_google_images(driver, nome_arquivo, query, diretorio)
    
    # 5. Baixa a imagem
    ext = '.webp'
    if '.jpg' in img_url.lower() or '.jpeg' in img_url.lower():
        ext = '.jpg'
    elif '.png' in img_url.lower():
        ext = '.png'
    
    caminho = os.path.join(diretorio, f"{nome_limpo}{ext}")
    print(f"   Baixando imagem...")
    
    if baixar_imagem(img_url, caminho):
        tamanho = os.path.getsize(caminho) / 1024
        print(f"   [OK] Salvo: {nome_limpo}{ext} ({tamanho:.0f} KB)")
        return True
    
    print(f"   [ERRO] Falha no download")
    return False


def buscar_google_images(driver, nome_arquivo, query, diretorio):
    """Fallback: busca no Google Images com safe search."""
    nome_limpo = limpar_nome(nome_arquivo)
    
    search_query = query.replace(' ', '+')
    url = f"https://www.google.com.br/search?q={search_query}&tbm=isch&safe=active"
    print(f"   Google Images: {query}")
    driver.get(url)
    time.sleep(3)
    
    # Clica na primeira imagem do resultado
    try:
        # Imagens de resultado do Google
        result_imgs = driver.find_elements(By.CSS_SELECTOR, 'div[data-ri] img, div.isv-r img')
        
        if not result_imgs:
            result_imgs = driver.find_elements(By.CSS_SELECTOR, '#search img, #islrg img')
        
        if result_imgs:
            # Clica na primeira
            result_imgs[0].click()
            time.sleep(2)
            
            # Pega a imagem grande do painel lateral
            large_imgs = driver.find_elements(By.CSS_SELECTOR, 'img[jsname="kn3ccd"], img.sFlh5c, img.iPVvYb')
            
            for limg in large_imgs:
                src = limg.get_attribute('src') or ''
                w = limg.size.get('width', 0)
                
                if src.startswith('http') and 'google' not in src and 'gstatic' not in src and w > 200:
                    ext = '.jpg'
                    if '.png' in src:
                        ext = '.png'
                    elif '.webp' in src:
                        ext = '.webp'
                    
                    caminho = os.path.join(diretorio, f"{nome_limpo}{ext}")
                    
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    }
                    try:
                        resp = requests.get(src, headers=headers, timeout=15)
                        if resp.status_code == 200 and len(resp.content) > 3000:
                            with open(caminho, 'wb') as f:
                                f.write(resp.content)
                            print(f"   [OK/Google] Salvo: {nome_limpo}{ext}")
                            return True
                    except:
                        pass
    except Exception as e:
        print(f"   [ERRO/Google] {e}")
    
    return False


def main():
    print("=" * 70)
    print("  DOWNLOAD DE IMAGENS - SACHES E LATAS PET FOOD")
    print("  Chrome VISIVEL - acompanhe o processo!")
    print("=" * 70)
    print(f"\n  Diretorio: {DIRETORIO_DESTINO}")
    print(f"  Produtos: {len(PRODUTOS)}")

    os.makedirs(DIRETORIO_DESTINO, exist_ok=True)

    # Chrome VISIVEL (sem headless)
    opts = Options()
    opts.add_argument('--disable-gpu')
    opts.add_argument('--no-sandbox')
    opts.add_argument('--window-size=1280,900')
    opts.add_argument('--lang=pt-BR')
    opts.add_argument('--disable-blink-features=AutomationControlled')
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option('useAutomationExtension', False)
    opts.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

    print("\nAbrindo Chrome (visivel)...")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opts
    )

    ok = 0
    erros = 0
    erros_lista = []

    try:
        for i, (nome_arquivo, query) in enumerate(PRODUTOS, 1):
            print(f"\n{'_' * 60}")
            print(f"  [{i}/{len(PRODUTOS)}] {nome_arquivo}")

            sucesso = buscar_produto(driver, nome_arquivo, query, DIRETORIO_DESTINO)

            if sucesso:
                ok += 1
            else:
                erros += 1
                erros_lista.append(nome_arquivo)

            time.sleep(2)

    except KeyboardInterrupt:
        print("\n\n  Interrompido pelo usuario!")
    except Exception as e:
        print(f"\n  Erro fatal: {e}")
    finally:
        print(f"\n{'=' * 70}")
        print(f"  RESUMO FINAL")
        print(f"{'=' * 70}")
        print(f"  Imagens OK: {ok}/{len(PRODUTOS)}")
        print(f"  Falhas: {erros}")
        if erros_lista:
            print(f"\n  Sem imagem:")
            for item in erros_lista:
                print(f"    - {item}")
        print(f"\n  Pasta: {DIRETORIO_DESTINO}")
        print(f"{'=' * 70}")
        
        input("\n  Pressione ENTER para fechar o Chrome...")
        driver.quit()


if __name__ == "__main__":
    main()
