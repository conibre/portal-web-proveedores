from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from app.models.usuario_model import UsuarioModel


class AuthService:

    LONGITUD_MINIMA_PASSWORD = 8

    @classmethod
    def generar_hash(
        cls,
        password: str
    ) -> str:
        """Genera el hash seguro de una contraseña."""

        if not password:
            raise ValueError(
                "Debe ingresar una contraseña."
            )

        if len(password) < cls.LONGITUD_MINIMA_PASSWORD:
            raise ValueError(
                "La contraseña debe tener al menos "
                f"{cls.LONGITUD_MINIMA_PASSWORD} caracteres."
            )

        return generate_password_hash(
            password
        )

    @staticmethod
    def autenticar(
        nombre_usuario: str,
        password: str
    ):
        """Valida las credenciales de acceso."""

        if not nombre_usuario or not password:
            return None

        nombre_usuario = (
            nombre_usuario
            .lower()
            .strip()
        )

        if not nombre_usuario:
            return None

        usuario = UsuarioModel.buscar_por_usuario(
            nombre_usuario
        )

        if usuario is None:
            return None

        if usuario.get("estado") != "activo":
            return None

        password_hash = usuario.get(
            "password_hash"
        )

        if not password_hash:
            return None

        password_correcta = check_password_hash(
            password_hash,
            password
        )

        if not password_correcta:
            return None

        if (
            usuario.get("rol") == "proveedor"
            and not usuario.get("proveedor_id")
        ):
            raise ValueError(
                "El usuario proveedor no se encuentra "
                "asociado a ningún proveedor."
            )

        return usuario

    @classmethod
    def crear_administrador_inicial(
        cls,
        nombre_usuario: str,
        email: str,
        password: str
    ):
        """
        Crea el administrador inicial
        si todavía no existe.
        """

        nombre_usuario = cls._normalizar_usuario(
            nombre_usuario
        )

        email = cls._normalizar_email(
            email
        )

        usuario_existente = (
            UsuarioModel.buscar_por_usuario(
                nombre_usuario
            )
        )

        if usuario_existente:
            return usuario_existente["_id"]

        password_hash = cls.generar_hash(
            password
        )

        return UsuarioModel.crear_usuario(
            nombre_usuario=nombre_usuario,
            email=email,
            password_hash=password_hash,
            rol="administrador"
        )

    @classmethod
    def crear_usuario_proveedor(
        cls,
        nombre_usuario: str,
        email: str,
        password: str,
        proveedor_id
    ):
        """Crea un usuario vinculado a un proveedor."""

        nombre_usuario = cls._normalizar_usuario(
            nombre_usuario
        )

        email = cls._normalizar_email(
            email
        )

        if proveedor_id is None:
            raise ValueError(
                "Debe seleccionar un proveedor."
            )

        proveedor_id = str(
            proveedor_id
        ).strip()

        if not proveedor_id:
            raise ValueError(
                "Debe seleccionar un proveedor."
            )

        usuario_existente = (
            UsuarioModel.buscar_por_proveedor_id(
                proveedor_id
            )
        )

        if usuario_existente:
            raise ValueError(
                "El proveedor ya tiene un usuario asociado."
            )

        password_hash = cls.generar_hash(
            password
        )

        return UsuarioModel.crear_usuario(
            nombre_usuario=nombre_usuario,
            email=email,
            password_hash=password_hash,
            rol="proveedor",
            proveedor_id=proveedor_id
        )

    @staticmethod
    def _normalizar_usuario(
        nombre_usuario: str
    ) -> str:
        """Valida y normaliza el nombre de usuario."""

        if not nombre_usuario:
            raise ValueError(
                "Debe ingresar un nombre de usuario."
            )

        nombre_usuario = (
            nombre_usuario
            .lower()
            .strip()
        )

        if not nombre_usuario:
            raise ValueError(
                "Debe ingresar un nombre de usuario."
            )

        return nombre_usuario

    @staticmethod
    def _normalizar_email(
        email: str
    ) -> str:
        """Valida y normaliza el correo electrónico."""

        if not email:
            raise ValueError(
                "Debe ingresar un correo electrónico."
            )

        email = email.lower().strip()

        if not email or "@" not in email:
            raise ValueError(
                "Debe ingresar un correo electrónico válido."
            )

        return email
