import ssl
import os
import time
from Bio import Entrez
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# --- 1. CONFIGURAÇÕES GERAIS ---
# Correção para SSL na rede da universidade
ssl._create_default_https_context = ssl._create_unverified_context

# SEU EMAIL (Obrigatório para o NCBI não te bloquear)
Entrez.email = "seu_email_aqui@exemplo.com"

# --- 2. LISTA DE BUSCAS ORGANIZADA ---
# Estrutura: ("Nome_da_Pasta", "Query_PubMed")
BUSCAS = [
    (
        "PDFs_01_Benchmark_Comparacao", 
        '("single-cell RNA-seq"[Title/Abstract] OR "scRNA-seq"[Title/Abstract]) '
        'AND ("data integration"[Title/Abstract] OR "harmonization"[Title/Abstract] OR "batch effect correction"[Title/Abstract]) '
        'AND ("benchmark"[Title/Abstract] OR "benchmarking"[Title/Abstract] OR "comparison"[Title/Abstract] OR "evaluation"[Title/Abstract] OR "performance assessment"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),
    (
        "PDFs_02_DeepLearning_Metodos", 
        '("single-cell RNA-seq"[Title/Abstract] OR "scRNA-seq"[Title/Abstract]) '
        'AND ("integration"[Title/Abstract] OR "harmonization"[Title/Abstract]) '
        'AND ("deep learning"[Title/Abstract] OR "autoencoder"[Title/Abstract] OR "variational inference"[Title/Abstract] OR "generative models"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),
    (
        "PDFs_03_BatchEffect_Revisao", 
        '("single-cell RNA-seq"[Title/Abstract] OR "scRNA-seq"[Title/Abstract]) '
        'AND ("batch effect"[Title/Abstract] OR "technical variation"[Title/Abstract]) '
        'AND ("challenges"[Title/Abstract] OR "computational methods"[Title/Abstract] OR "review"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),
    (
        "PDFs_04_Atlas_Aplicacao", 
        '("single-cell RNA-seq"[Title/Abstract] OR "scRNA-seq"[Title/Abstract]) '
        'AND ("integration"[Title/Abstract] OR "harmonization"[Title/Abstract]) '
        'AND ("cell atlas"[Title/Abstract] OR "cross-tissue"[Title/Abstract] OR "large-scale"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),
     # GAP 2 — Integração multi-coorte
    (
        "PDFs_02_MultiCohort_Integration",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("data integration"[Title/Abstract] OR "cross-cohort"[Title/Abstract] OR "multi-cohort"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 3 — Correção de batch effect (base conceitual)
    (
        "PDFs_03_BatchEffect_Review",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("batch effect"[Title/Abstract] OR "technical variation"[Title/Abstract]) '
        'AND ("review"[Title/Abstract] OR "challenges"[Title/Abstract] OR "overview"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 4 — Deep learning para harmonização
    (
        "PDFs_04_DeepLearning_Harmonizacao",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("harmonization"[Title/Abstract] OR "integration"[Title/Abstract]) '
        'AND ("deep learning"[Title/Abstract] OR "autoencoder"[Title/Abstract] OR "variational autoencoder"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 5 — Preservação de sinal biológico / células raras
    (
        "PDFs_05_RareCell_BiologicalSignal",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("harmonization"[Title/Abstract]) '
        'AND ("rare cell"[Title/Abstract] OR "biological variance"[Title/Abstract] OR "cell identity"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 6 — scRNA-seq + Doenças neurodegenerativas (Alzheimer)
    (
        "PDFs_06_Alzheimer_Neuro",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("harmonization"[Title/Abstract] OR "data integration"[Title/Abstract]) '
        'AND ("Alzheimer"[Title/Abstract] OR "neurodegenerative"[Title/Abstract] OR "brain"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 7 — Integração scRNA-seq + spatial transcriptomics
    (
        "PDFs_07_Spatial_Integration",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("spatial transcriptomics"[Title/Abstract]) '
        'AND ("integration"[Title/Abstract] OR "harmonization"[Title/Abstract]) '
        'AND "free full text"[sb]'
    ),

    # GAP 8 — Pipelines e workflows reprodutíveis
    (
        "PDFs_08_Pipelines_Workflows",
        '("scRNA-seq"[Title/Abstract]) '
        'AND ("pipeline"[Title/Abstract] OR "workflow"[Title/Abstract]) '
        'AND ("harmonization"[Title/Abstract] OR "batch correction"[Title/Abstract]) '
        'AND "free full text"[sb]'
    )
    
]

# --- 3. PREPARAR O NAVEGADOR (SELENIUM) ---
chrome_options = Options()
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
# chrome_options.add_argument("--headless") # Descomente se quiser rodar sem ver a janela
chrome_options.add_experimental_option("prefs", {
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "plugins.always_open_pdf_externally": True
})

print("Iniciando navegador automatizado...")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

try:
    # --- 4. LOOP PRINCIPAL (Executa cada item da lista BUSCAS) ---
    for nome_pasta, query in BUSCAS:
        print(f"\n" + "="*60)
        print(f"INICIANDO TEMA: {nome_pasta}")
        print(f"="*60)
        
        # Cria a pasta específica
        pasta_absoluta = os.path.join(os.getcwd(), nome_pasta)
        if not os.path.exists(pasta_absoluta):
            os.makedirs(pasta_absoluta)
        
        # Configura o Chrome para baixar NESTA pasta
        driver.execute_cdp_cmd("Page.setDownloadBehavior", {
            "behavior": "allow",
            "downloadPath": pasta_absoluta
        })

        # A. Busca no PubMed
        print(f"1. Pesquisando query no PubMed...")
        # Baixando até 100 por tema (Total potencial de 400 artigos)
        handle = Entrez.esearch(db="pubmed", term=query, retmax=100) 
        record = Entrez.read(handle)
        id_list = record["IdList"]
        handle.close()
        
        print(f"   -> Encontrados: {len(id_list)} artigos disponíveis.")

        if id_list:
            # B. Obtendo detalhes para achar o PDF
            print("2. Verificando links PMC...")
            handle = Entrez.efetch(db="pubmed", id=id_list, retmode="xml")
            articles = Entrez.read(handle)
            handle.close()
            
            sucesso_tema = 0
            
            for article in articles['PubmedArticle']:
                try:
                    # Tenta achar o ID do PMC (PubMed Central)
                    ids = article['PubmedData']['ArticleIdList']
                    pmc_id = None
                    for id_obj in ids:
                        if id_obj.attributes['IdType'] == 'pmc':
                            pmc_id = str(id_obj)
                            break
                    
                    if pmc_id:
                        if not pmc_id.startswith('PMC'): pmc_id = f"PMC{pmc_id}"
                        
                        # Verifica se arquivo já existe
                        path_pdf = os.path.join(pasta_absoluta, f"{pmc_id}.pdf")
                        
                        if not os.path.exists(path_pdf):
                            # URL Padrão de download
                            url = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmc_id}/pdf/"
                            
                            driver.get(url)
                            print(f"   [BAIXANDO] {pmc_id}...")
                            
                            # Pausa essencial para o download terminar e evitar bloqueio
                            time.sleep(4) 
                            sucesso_tema += 1
                        else:
                            print(f"   [JÁ EXISTE] {pmc_id}")
                    else:
                        # Artigo não tem versão gratuita no PMC
                        pass 

                except Exception as e:
                    print(f"   [ERRO LEVE] {e}")
            
            print(f"\n-> Fim do tema '{nome_pasta}'. Novos downloads: {sucesso_tema}")
        else:
            print("-> Nenhum artigo encontrado (Verifique se os termos estão corretos).")

finally:
    print("\n" + "="*60)
    print("Encerrando navegador...")
    time.sleep(5) # Tempo extra para garantir último download
    driver.quit()
    print("Processo Completo Finalizado! Verifique as pastas criadas.")