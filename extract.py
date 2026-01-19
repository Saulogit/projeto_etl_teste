import pandas as pd
import requests
import json
from dotenv import load_dotenv
import os
from google import genai
import time

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


playstation_api_url = "https://bootcamp-ciencia-dados-com-python.onrender.com"

# Carregamento dos dados (extract)
df = pd.read_csv("planilha_teste.csv")
player_ids = df["PlayerID"].tolist()
print(player_ids)

#leitura dos dados da API
def get_player(player_id):
    response = requests.get(f"{playstation_api_url}/players/{player_id}")
    return response.json() if response.status_code == 200 else None

# Lista de jogadores extraída da API
player_list = [player for player_id in player_ids if (player := get_player(player_id)) is not None]
print(json.dumps(player, indent=4))

# Geração de notícias personalizadas usando o modelo generativo
def generate_ai_news(player):
    full_prompt = (
        "Contexto: Você é um assistente prestativo que gera recomendações de jogos PlayStation.\n"
        f"Instrução: Crie uma mensagem curta de recomendação para o jogador {player['name']} "
        f"que gosta do gênero {player['favorite_genre']}."
    )
    
    try:
        
        response = client.models.generate_content(
            model="models/gemini-2.0-flash", 
            contents=full_prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"Erro ao gerar notícia: {e}"

for player in player_list:
    news = generate_ai_news(player)
    print(f"Novidades para {player['name']}: {news}\n")
    print("Aguardando 15 segundos para respeitar o limite da API...")
    time.sleep(15)


# Atualização dos dados na API (load)
def update_player(player):
    response = requests.put(
        f"{playstation_api_url}/players/{player['id']}",
        json=player
    )
    return True if response.status_code == 200 else False
# Atualiza os jogadores com as notícias geradas
for player in player_list:
    success = update_player(player)
    print(f"Atualização do jogador {player['name']} confirmada? {success}")