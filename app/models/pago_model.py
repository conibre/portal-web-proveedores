from bson import ObjectId
from bson.errors import InvalidId
from flask import current_app
from pymongo.collection import Collection


class PagoModel:

    @staticmethod
    def obtener_coleccion() -> Collection:
        """Devuelve la colección pagos de MongoDB."""

        return current_app.db["pagos"]

    @classmethod
    def crear(
        cls,
        datos: dict
    ):
        """Inserta un pago y devuelve su identificador."""

        resultado = (
            cls.obtener_coleccion()
            .insert_one(datos)
        )

        return resultado.inserted_id

    @classmethod
    def listar_todos(cls) -> list:
        """
        Devuelve todos los pagos, comenzando
        por los registrados más recientemente.
        """

        return list(
            cls.obtener_coleccion()
            .find()
            .sort(
                [
                    ("fecha_alta", -1),
                    ("fecha_pago", -1)
                ]
            )
        )

    @classmethod
    def buscar_por_id(
        cls,
        pago_id: str
    ):
        """Busca un pago por su identificador."""

        try:
            object_id = ObjectId(
                pago_id
            )

        except (InvalidId, TypeError):
            return None

        return cls.obtener_coleccion().find_one(
            {
                "_id": object_id
            }
        )

    @classmethod
    def actualizar(
        cls,
        pago_id: str,
        datos: dict
    ) -> bool:
        """Actualiza los datos de un pago."""

        try:
            object_id = ObjectId(
                pago_id
            )

        except (InvalidId, TypeError):
            return False

        resultado = (
            cls.obtener_coleccion()
            .update_one(
                {
                    "_id": object_id
                },
                {
                    "$set": datos
                }
            )
        )

        return resultado.matched_count == 1
