from pymongo import MongoClient
from pymongo.server_api import ServerApi

uri = "mongodb+srv://admin:1234@cluster0.n0kbph3.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

# Création du client avec Stable API (recommandé)
client = MongoClient(uri, server_api=ServerApi('1'))

# Test de connexion (ping)
try:
    client.admin.command('ping')
    print("Connexion réussie à MongoDB Atlas !")
except Exception as e:
    print("Erreur de connexion :", e)

db = client["hp_laptops"]
collection = db["products"]