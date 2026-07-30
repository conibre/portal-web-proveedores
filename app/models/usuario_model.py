from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import current_app
from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError


class UsuarioModel:

    @staticmethod
    def obtener_coleccion() -> Collection:
        """Obtiene la colección usuarios de MongoDB."""

        return current_app.db["usuarios"]

    @classmethod
    def crear_indices(cls) -> None:
        """Crea índices para evitar usuarios duplicados."""

        coleccion = cls.obtener_coleccion()

        coleccion.create_index(
            "nombre_usuario",
            unique=True
        )

        coleccion.create_index(
            "email",
            unique=True
        )

        coleccion.create_index(
            "proveedor_id",
            unique=True,
            sparse=True
        )

    @classmethod
    def listar_todos(cls) -> list:
        """
        Devuelve todos los usuarios ordenados
        por nombre de usuario.
        """

        return list(
            cls.obtener_coleccion()
            .find()
            .sort(
                "nombre_usuario",
                1
            )
        )

    @classmethod
    def buscar_por_usuario(
        cls,
        nombre_usuario: str
    ):
        """Busca un usuario por su nombre de usuario."""

        if not nombre_usuario:
            return None

        return cls.obtener_coleccion().find_one(
            {
                "nombre_usuario":
                    nombre_usuario.lower().strip()
            }
        )

    @classmethod
    def buscar_por_email(
        cls,
        email: str
    ):
        """Busca un usuario por su correo electrónico."""

        if not email:
            return None

        return cls.obtener_coleccion().find_one(
            {
                "email":
                    email.lower().strip()
            }
        )

    @classmethod
    def buscar_por_id(
        cls,
        usuario_id: str
    ):
        """Busca un usuario por su identificador."""

        try:
            object_id = ObjectId(
                usuario_id
            )

        except (InvalidId, TypeError):
            return None

        return cls.obtener_coleccion().find_one(
            {
                "_id": object_id
            }
        )

    @classmethod
    def buscar_por_proveedor_id(
        cls,
        proveedor_id: str
    ):
        """Busca el usuario asociado a un proveedor."""

        if not proveedor_id:
            return None

        return cls.obtener_coleccion().find_one(
            {
                "proveedor_id": proveedor_id
            }
        )

    @classmethod
    def crear_usuario(
        cls,
        nombre_usuario: str,
        email: str,
        password_hash: str,
        rol: str,
        proveedor_id=None
    ):
        """Registra un nuevo usuario en MongoDB."""

        fecha_actual = datetime.now(
            timezone.utc
        )

        documento = {
            "nombre_usuario":
                nombre_usuario.lower().strip(),
            "email":
                email.lower().strip(),
            "password_hash":
                password_hash,
            "rol":
                rol,
            "estado":
                "activo",
            "intentos_fallidos":
                0,
            "fecha_creacion":
                fecha_actual,
            "fecha_modificacion":
                fecha_actual
        }

        if proveedor_id is not None:
            documento["proveedor_id"] = (
                proveedor_id
            )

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
                "El nombre de usuario, el correo o el "
                "proveedor ya se encuentra asociado a "
                "otro usuario."
            ) from error

    @classmethod
    def actualizar_usuario(
        cls,
        usuario_id: str,
        datos: dict
    ) -> bool:
        """
        Actualiza el nombre, correo, rol
        y proveedor asociado a un usuario.
        """

        try:
            object_id = ObjectId(
                usuario_id
            )

        except (InvalidId, TypeError):
            return False

        campos_actualizados = {
            "nombre_usuario":
                datos["nombre_usuario"]
                .lower()
                .strip(),
            "email":
                datos["email"]
                .lower()
                .strip(),
            "rol":
                datos["rol"],
            "fecha_modificacion":
                datetime.now(
                    timezone.utc
                )
        }

        actualizacion = {
            "$set": campos_actualizados
        }

        if datos["rol"] == "proveedor":
            proveedor_id = datos.get(
                "proveedor_id"
            )

            if not proveedor_id:
                raise ValueError(
                    "Debe seleccionar un proveedor "
                    "para el usuario con rol proveedor."
                )

            actualizacion["$set"]["proveedor_id"] = (
                proveedor_id
            )

        else:
            actualizacion["$unset"] = {
                "proveedor_id": ""
            }

        try:
            resultado = (
                cls.obtener_coleccion()
                .update_one(
                    {
                        "_id": object_id
                    },
                    actualizacion
                )
            )

            return resultado.matched_count == 1

        except DuplicateKeyError as error:
            raise ValueError(
                "El nombre de usuario, el correo o el "
                "proveedor ya se encuentra asociado a "
                "otro usuario."
            ) from error

    @classmethod
    def cambiar_estado(
        cls,
        usuario_id: str,
        nuevo_estado: str
    ) -> bool:
        """Activa o desactiva un usuario."""

        try:
            object_id = ObjectId(
                usuario_id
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
                        "estado":
                            nuevo_estado,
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
    def actualizar_password(
        cls,
        usuario_id: str,
        password_hash: str
    ) -> bool:
        """Actualiza la contraseña de un usuario."""

        try:
            object_id = ObjectId(
                usuario_id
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
                        "password_hash":
                            password_hash,
                        "intentos_fallidos":
                            0,
                        "fecha_modificacion":
                            datetime.now(
                                timezone.utc
                            )
                    }
                }
            )
        )

        return resultado.matched_count == 1
