import re

from app.models.proveedor_model import ProveedorModel
from app.models.usuario_model import UsuarioModel
from app.services.auth_service import AuthService


class UsuarioService:

    ROLES_VALIDOS = {
        "administrador",
        "proveedor"
    }

    ESTADOS_VALIDOS = {
        "activo",
        "inactivo"
    }

    @staticmethod
    def _obtener_texto(
        datos: dict,
        campo: str
    ) -> str:
        """
        Obtiene un campo y lo convierte
        de forma segura en texto.
        """

        valor = datos.get(
            campo,
            ""
        )

        if valor is None:
            return ""

        return str(valor).strip()

    @classmethod
    def validar_datos(
        cls,
        datos: dict,
        password_obligatoria: bool = True
    ) -> dict:
        """
        Valida y normaliza los datos
        del formulario de usuario.
        """

        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos del usuario no son válidos."
            )

        nombre_usuario = cls._obtener_texto(
            datos,
            "nombre_usuario"
        ).lower()

        email = cls._obtener_texto(
            datos,
            "email"
        ).lower()

        password = datos.get(
            "password",
            ""
        )

        if password is None:
            password = ""

        password = str(password)

        rol = cls._obtener_texto(
            datos,
            "rol"
        ).lower()

        proveedor_id = cls._obtener_texto(
            datos,
            "proveedor_id"
        )

        if not nombre_usuario:
            raise ValueError(
                "El nombre de usuario es obligatorio."
            )

        if len(nombre_usuario) < 4:
            raise ValueError(
                "El nombre de usuario debe tener "
                "al menos 4 caracteres."
            )

        if " " in nombre_usuario:
            raise ValueError(
                "El nombre de usuario no puede "
                "contener espacios."
            )

        patron_usuario = r"^[a-z0-9_.-]+$"

        if not re.match(
            patron_usuario,
            nombre_usuario
        ):
            raise ValueError(
                "El nombre de usuario solo puede contener "
                "letras, números, puntos, guiones y guiones bajos."
            )

        if not email:
            raise ValueError(
                "El correo electrónico es obligatorio."
            )

        patron_email = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(
            patron_email,
            email
        ):
            raise ValueError(
                "Debe ingresar un correo electrónico válido."
            )

        if rol not in cls.ROLES_VALIDOS:
            raise ValueError(
                "El rol seleccionado no es válido."
            )

        if password_obligatoria:
            cls.validar_password(
                password
            )

        if rol == "proveedor":

            if not proveedor_id:
                raise ValueError(
                    "Debe seleccionar un proveedor."
                )

            proveedor = ProveedorModel.buscar_por_id(
                proveedor_id
            )

            if proveedor is None:
                raise ValueError(
                    "El proveedor seleccionado no existe."
                )

            if proveedor.get("estado") != "activo":
                raise ValueError(
                    "No se puede asociar un usuario "
                    "a un proveedor inactivo."
                )

        else:
            proveedor_id = None

        return {
            "nombre_usuario": nombre_usuario,
            "email": email,
            "password": password,
            "rol": rol,
            "proveedor_id": proveedor_id
        }

    @staticmethod
    def validar_password(
        password: str
    ) -> None:
        """
        Valida una contraseña antes
        de guardarla.
        """

        if password is None:
            password = ""

        password = str(password)

        if not password:
            raise ValueError(
                "La contraseña es obligatoria."
            )

        if len(password) < 8:
            raise ValueError(
                "La contraseña debe tener "
                "al menos 8 caracteres."
            )

    @staticmethod
    def obtener_usuarios() -> list:
        """
        Obtiene los usuarios y agrega
        los datos del proveedor asociado.
        """

        usuarios = UsuarioModel.listar_todos()

        for usuario in usuarios:

            proveedor_id = usuario.get(
                "proveedor_id"
            )

            proveedor = None

            if proveedor_id:
                proveedor = (
                    ProveedorModel.buscar_por_id(
                        str(proveedor_id)
                    )
                )

            usuario["proveedor"] = proveedor

        return usuarios

    @classmethod
    def registrar_usuario(
        cls,
        datos: dict
    ):
        """
        Valida y registra un nuevo usuario.
        """

        datos_validados = cls.validar_datos(
            datos,
            password_obligatoria=True
        )

        usuario_mismo_nombre = (
            UsuarioModel.buscar_por_usuario(
                datos_validados["nombre_usuario"]
            )
        )

        if usuario_mismo_nombre:
            raise ValueError(
                "Ya existe un usuario registrado "
                "con ese nombre."
            )

        usuario_mismo_email = (
            UsuarioModel.buscar_por_email(
                datos_validados["email"]
            )
        )

        if usuario_mismo_email:
            raise ValueError(
                "Ya existe un usuario registrado "
                "con ese correo electrónico."
            )

        proveedor_id = datos_validados[
            "proveedor_id"
        ]

        if proveedor_id:

            usuario_del_proveedor = (
                UsuarioModel.buscar_por_proveedor_id(
                    proveedor_id
                )
            )

            if usuario_del_proveedor:
                raise ValueError(
                    "El proveedor seleccionado ya tiene "
                    "un usuario asociado."
                )

        password_hash = AuthService.generar_hash(
            datos_validados["password"]
        )

        return UsuarioModel.crear_usuario(
            nombre_usuario=(
                datos_validados["nombre_usuario"]
            ),
            email=datos_validados["email"],
            password_hash=password_hash,
            rol=datos_validados["rol"],
            proveedor_id=proveedor_id
        )

    @staticmethod
    def obtener_usuario_por_id(
        usuario_id: str
    ):
        """
        Busca un usuario y valida que exista.
        """

        if not usuario_id:
            raise ValueError(
                "Debe indicar un usuario."
            )

        usuario = UsuarioModel.buscar_por_id(
            str(usuario_id)
        )

        if usuario is None:
            raise ValueError(
                "El usuario solicitado no existe."
            )

        return usuario

    @classmethod
    def actualizar_usuario(
        cls,
        usuario_id: str,
        datos: dict
    ) -> None:
        """
        Valida y actualiza los datos
        principales de un usuario.
        """

        usuario_actual = (
            cls.obtener_usuario_por_id(
                usuario_id
            )
        )

        datos_validados = cls.validar_datos(
            datos,
            password_obligatoria=False
        )

        usuario_mismo_nombre = (
            UsuarioModel.buscar_por_usuario(
                datos_validados["nombre_usuario"]
            )
        )

        if (
            usuario_mismo_nombre
            and usuario_mismo_nombre["_id"]
            != usuario_actual["_id"]
        ):
            raise ValueError(
                "Ya existe otro usuario registrado "
                "con ese nombre."
            )

        usuario_mismo_email = (
            UsuarioModel.buscar_por_email(
                datos_validados["email"]
            )
        )

        if (
            usuario_mismo_email
            and usuario_mismo_email["_id"]
            != usuario_actual["_id"]
        ):
            raise ValueError(
                "Ya existe otro usuario registrado "
                "con ese correo electrónico."
            )

        proveedor_id = datos_validados[
            "proveedor_id"
        ]

        if proveedor_id:

            usuario_del_proveedor = (
                UsuarioModel.buscar_por_proveedor_id(
                    proveedor_id
                )
            )

            if (
                usuario_del_proveedor
                and usuario_del_proveedor["_id"]
                != usuario_actual["_id"]
            ):
                raise ValueError(
                    "El proveedor seleccionado ya tiene "
                    "otro usuario asociado."
                )

        datos_actualizacion = {
            "nombre_usuario": datos_validados[
                "nombre_usuario"
            ],
            "email": datos_validados[
                "email"
            ],
            "rol": datos_validados[
                "rol"
            ],
            "proveedor_id": proveedor_id
        }

        actualizado = (
            UsuarioModel.actualizar_usuario(
                str(usuario_id),
                datos_actualizacion
            )
        )

        if not actualizado:
            raise ValueError(
                "No fue posible actualizar el usuario."
            )

    @classmethod
    def cambiar_estado(
        cls,
        usuario_id: str,
        nuevo_estado: str
    ) -> None:
        """
        Activa o desactiva un usuario.
        """

        cls.obtener_usuario_por_id(
            usuario_id
        )

        nuevo_estado = str(
            nuevo_estado
        ).strip().lower()

        if nuevo_estado not in cls.ESTADOS_VALIDOS:
            raise ValueError(
                "El estado indicado no es válido."
            )

        actualizado = UsuarioModel.cambiar_estado(
            str(usuario_id),
            nuevo_estado
        )

        if not actualizado:
            raise ValueError(
                "No fue posible modificar "
                "el estado del usuario."
            )

    @classmethod
    def cambiar_password(
        cls,
        usuario_id: str,
        nueva_password: str
    ) -> None:
        """
        Valida y modifica la contraseña.
        """

        cls.obtener_usuario_por_id(
            usuario_id
        )

        cls.validar_password(
            nueva_password
        )

        password_hash = AuthService.generar_hash(
            nueva_password
        )

        actualizado = (
            UsuarioModel.actualizar_password(
                str(usuario_id),
                password_hash
            )
        )

        if not actualizado:
            raise ValueError(
                "No fue posible modificar "
                "la contraseña."
            )
