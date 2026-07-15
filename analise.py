import json
import requests
import os
from dotenv import load_dotenv

load_dotenv()  # Carrega as variáveis do .env

API_BASE = os.getenv("API_BASE")
USUARIO = os.getenv("admin")
SENHA = os.getenv("password123")

# 1. Autenticação e obtenção do Token
login = requests.post(
    f"{API_BASE}/api/login",
    json={
        "username": USUARIO,
        "password": SENHA
    },
    timeout=30
)

login.raise_for_status()
token = login.json()["accessToken"]

# 2. Requisição dos dados de curadoria
resposta = requests.get(
    f"{API_BASE}/api/curation",
    headers={
        "Authorization": f"Bearer {token}"
    },
    timeout=30
)

if resposta.ok:
    dados = resposta.json()
    
    # Mapeia os status únicos encontrados
    todos_os_status = list(set(artigo.get('status') for artigo in dados if artigo.get('status')))
    
    # Inicializa as listas que vão alimentar o nosso JSON
    lista_aprovados = []
    lista_rejeitados = []
    
    # -------------------------------------------------------------------------
    # Loop 1: Alimenta a lista de Aprovados por IA
    # -------------------------------------------------------------------------
    for artigo in dados:
        if artigo.get('status') == "Aprovado por IA":
            id_artigo = artigo.get('_id') or artigo.get('id')
            lista_aprovados.append({
                "id": id_artigo,
                "title": artigo.get('title')
            })

    # -------------------------------------------------------------------------
    # Loop 2: Alimenta a lista de Rejeitados
    # -------------------------------------------------------------------------
    for artigo in dados:
        if artigo.get('status') == "Rejeitado":
            id_artigo = artigo.get('_id') or artigo.get('id')
            lista_rejeitados.append({
                "id": id_artigo,
                "title": artigo.get('title')
            })
            
    # -------------------------------------------------------------------------
    # PASSO 3: Estruturar o dicionário de dados
    # -------------------------------------------------------------------------
    estrutura_final = {
        "status_mapeados": todos_os_status,
        "total_geral_payload": len(dados),
        "categoria_aprovados": {
            "total": len(lista_aprovados),
            "artigos": lista_aprovados
        },
        "categoria_rejeitados": {
            "total": len(lista_rejeitados),
            "artigos": lista_rejeitados
        }
    }
    
    # -------------------------------------------------------------------------
    # PASSO FINAL: Criar e escrever o ARQUIVO JSON no disco
    # -------------------------------------------------------------------------
    # Abre (ou cria) um arquivo chamado 'resultado_artigos.json' em modo de escrita ('w')
    with open("resultado_artigos.json", "w", encoding="utf-8") as arquivo:
        # Escreve a estrutura diretamente no arquivo com formatação identada
        json.dump(estrutura_final, arquivo, indent=4, ensure_ascii=False)
        
    print("✨ Arquivo 'resultado_artigos.json' criado e gravado com sucesso!")
        
else:
    print(f"Erro na API. Status: {resposta.status_code}")
