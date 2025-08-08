# core/mongo.py
from pymongo import MongoClient
import os

MONGO_URI = os.getenv(
    "MONGO_URI", "mongodb+srv://srinivasbalam02:Srinivas2003@cluster0.itzdy6h.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

client = MongoClient(MONGO_URI)
db = client['examdb']

# Usage example:
# db['users'].insert_one({...})
