from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import current_app
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError


class FacturaModel:

    @staticmethod
    def obtener_coleccion() -> Collection:
        """Devuelve la colección facturas de MongoDB."""

        return current_app.db["facturas"]

    @classmethod
    def crear_indices(cls) -> None:
        """
        Evita facturas duplicadas por número
        y proveedor.
        """

        cls.obtener_coleccion().create_index(
            [
                ("numero", 1),
                ("proveedor_id", 1)
            ],
            unique=True,
         )

    @classmethod
    def listar_todas(cls) -> list:
        """
        Devuelve todas las facturas ordenadas
        desde la más reciente.
        """

        return list(
            cls.obtener_coleccion()
            .find()
            .sort(
                "fecha_creacion",
                -1
            )
        )

    @classmethod
    def listar_por_proveedor(
        cls,
        proveedor_id: str
    ) -> list:
        """
        Devuelve las facturas pertenecientes
        a un proveedor.
        """

        try:
            proveedor_object_id = ObjectId(
                proveedor_id
            )

        except (InvalidId, TypeError):
            return []

        return list(
            cls.obtener_coleccion()
            .find(
                {
                    "proveedor_id":
                        proveedor_object_id
                }
            )
            .sort(
                "fecha_creacion",
                -1
            )
        )

    @classmethod
    def buscar_por_id(
        cls,
        factura_id: str
    ):
        """Busca una factura por su identificador."""

        try:
            object_id = ObjectId(
                factura_id
            )

        except (InvalidId, TypeError):
            return None

        return cls.obtener_coleccion().find_one(
            {
                "_id": object_id
            }
        )

    @classmethod
    def buscar_por_numero_y_proveedor(
        cls,
        numero: str,
        proveedor_id: str
    ):
        """
        Busca una factura utilizando su número
        y proveedor.
        """

        try:
            proveedor_object_id = ObjectId(
                proveedor_id
            )

        except (InvalidId, TypeError):
            return None

        return cls.obtener_coleccion().find_one(
            {
                "numero": numero,
                "proveedor_id":
                    proveedor_object_id
            }
        )

    @classmethod
    def cambiar_estado(
        cls,
        factura_id: str,
        nuevo_estado: str
    ) -> bool:
        """Modifica el estado de una factura."""

        try:
            object_id = ObjectId(
                factura_id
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
                    "$set": {
                        "estado": nuevo_estado,
                        "fecha_modificacion":
                            datetime.now(
                                timezone.utc
                            )
                    }
                }
            )
        )

        return resultado.matched_count == 1

    @classmethod
    def crear_factura(
        cls,
        datos: dict
    ):
        """Inserta una factura nueva en MongoDB."""

        try:
            proveedor_object_id = ObjectId(
                datos["proveedor_id"]
            )

        except (InvalidId, TypeError):
            raise ValueError(
                "El identificador del proveedor "
                "no es válido."
            )

        fecha_actual = datetime.now(
            timezone.utc
        )

        documento = {
            "numero": datos["numero"],
            "proveedor_id":
                proveedor_object_id,
            "fecha": datos["fecha"],
            "vencimiento":
                datos["vencimiento"],
            "importe": datos["importe"],
            "moneda": datos["moneda"],
            "tipo_cambio":
                datos["tipo_cambio"],
            "estado": "pendiente",
            "observaciones":
                datos["observaciones"],
            "fecha_creacion":
                fecha_actual,
            "fecha_modificacion":
                fecha_actual
        }

        try:
            resultado = (
                cls.obtener_coleccion()
                .insert_one(
                    documento
                )
            )

            return resultado.inserted_id

        except DuplicateKeyError as error:
            raise ValueError(
                "Ya existe una factura con ese número "
                "para el proveedor seleccionado."
            ) from error
