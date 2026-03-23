import requests as re

#Zadanie 1
# pokemon_name = input("Jakiego pokemona chcesz poszukać?: \n")
# user_pokemon = re.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}")

# if user_pokemon.status_code == 200:
#     pokemon_data = user_pokemon.json()
#     #WYpisanie danych pokemona
#     print("\n")
#     print(f"Waga pokemona {pokemon_name}: {pokemon_data["weight"]}")
#     print(f"Typ pokemona {pokemon_name}: {pokemon_data["types"][0]["type"]["name"]}")
#     print("\n")
#     #Wypisanie wszystkich ruchów pokemona
#     for move in pokemon_data.get("moves"):
#         print(f"Dostępne ruchy: {move["move"]["name"]}")
# else:
#     print("Nie ma takiego pokemona")

