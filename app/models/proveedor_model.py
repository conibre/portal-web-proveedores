from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import current_app
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError


class ProveedorModel:

    @staticmethod
    def obtener_coleccion() -> Collection:
        """Devuelve la colección proveedores de MongoDB."""

        return current_app.db["proveedores"]

    @classmethod
    def crear_indices(cls) -> None:
        """
        Evita que se registren proveedores
        con el mismo CUIT.
        """

        cls.obtener_coleccion().create_index(
            "cuit",
            unique=True,
        )

    @classmethod
    def listar_todos(cls) -> list:
        """
        Devuelve todos los proveedores
        ordenados por razón social.
        """

        return list(
            cls.obtener_coleccion()
            .find()
            .sort(
                "razon_social",
                1
            )
        )

    @classmethod
    def buscar_por_cuit(
        cls,
        cuit: str
    ):
        """Busca un proveedor utilizando su CUIT."""

        return cls.obtener_coleccion().find_one(
            {
                "cuit": cuit
            }
        )

    @classmethod
    def buscar_por_id(
        cls,
        proveedor_id: str
    ):
        """Busca un proveedor por su identificador."""

        try:
            object_id = ObjectId(
                proveedor_id
            )

        except (InvalidId, TypeError):
            return None

        return cls.obtener_coleccion().find_one(
            {
                "_id": object_id
            }
        )

    @classmethod
    def actualizar_proveedor(
        cls,
        proveedor_id: str,
        datos: dict
    ) -> bool:
        """
        Actualiza los datos principales
        de un proveedor.
        """

        try:
            object_id = ObjectId(
                proveedor_id
            )

        except (InvalidId, TypeError):
            return False

        try:
            resultado = (
                cls.obtener_coleccion()
                .update_one(
                    {
                        "_id": object_id
                    },
                    {
                        "$set": {
                            "razon_social":
                                datos["razon_social"],
                            "cuit":
                                datos["cuit"],
                            "email":
                                datos["email"],
                            "telefono":
                                datos["telefono"],
                            "direccion":
                                datos["direccion"],
                            "condicion_pago":
                                datos["condicion_pago"],
                            "fecha_modificacion":
                                datetime.now(
                                    timezone.utc
                                )
                        }
                    }
                )
            )

        except DuplicateKeyError as error:
            raise ValueError(
                "Ya existe otro proveedor "
                "registrado con ese CUIT."
            ) from error

        return resultado.matched_count == 1

    @classmethod
    def cambiar_estado(
        cls,
        proveedor_id: str,
        nuevo_estado: str
    ) -> bool:
        """Activa o desactiva un proveedor."""

        try:
            object_id = ObjectId(
                proveedor_id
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
    def crear_proveedor(
        cls,
        datos: dict
    ):
        """Inserta un proveedor nuevo en MongoDB."""

        fecha_actual = datetime.now(
            timezone.utc
        )

        documento = {
            "razon_social":
                datos["razon_social"],
            "cuit":
                datos["cuit"],
            "email":
                datos["email"],
            "telefono":
                datos["telefono"],
            "direccion":
                datos["direccion"],
            "condicion_pago":
                datos["condicion_pago"],
            "estado":
                "activo",
            "fecha_alta":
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
                "Ya existe un proveedor registrado "
                "con ese CUIT."
            ) from error
