import os

from pymongo import MongoClient
from pymongo.database import Database


cliente_mongo: MongoClient | None = None
base_datos: Database | None = None


def conectar_mongodb() -> Database:
    """
    Crea la conexión con MongoDB.

    Si la conexión ya fue creada,
    reutiliza la existente.
    """

    global cliente_mongo
    global base_datos

    if base_datos is not None:
        return base_datos

    mongo_uri = os.getenv(
        "MONGO_URI"
    )

    if not mongo_uri:
        raise ValueError(
            "No se encontró la variable "
            "MONGO_URI en el archivo .env."
        )

    cliente_mongo = MongoClient(
        mongo_uri,
        serverSelectionTimeoutMS=5000
    )

    # Verifica que MongoDB responda
    cliente_mongo.admin.command(
        "ping"
    )

    base_datos = (
        cliente_mongo.get_database()
    )

    return base_datos
