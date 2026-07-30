import re

from app.models.proveedor_model import ProveedorModel


class ProveedorService:

    CONDICIONES_PAGO_VALIDAS = {
        15,
        30,
        45,
        60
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
        Obtiene un valor del diccionario y lo convierte
        de forma segura en texto.
        """

        valor = datos.get(
            campo,
            ""
        )

        if valor is None:
            return ""

        return str(valor).strip()

    @staticmethod
    def normalizar_cuit(cuit) -> str:
        """
        Elimina guiones, espacios y cualquier carácter
        que no sea numérico.
        """

        if cuit is None:
            return ""

        return re.sub(
            r"\D",
            "",
            str(cuit)
        )

    @classmethod
    def validar_datos(
        cls,
        datos: dict
    ) -> dict:
        """
        Valida y normaliza los datos enviados
        desde el formulario.
        """

        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos del proveedor no son válidos."
            )

        razon_social = cls._obtener_texto(
            datos,
            "razon_social"
        )

        cuit = cls.normalizar_cuit(
            datos.get(
                "cuit",
                ""
            )
        )

        email = cls._obtener_texto(
            datos,
            "email"
        ).lower()

        telefono = cls._obtener_texto(
            datos,
            "telefono"
        )

        direccion = cls._obtener_texto(
            datos,
            "direccion"
        )

        condicion_pago_texto = cls._obtener_texto(
            datos,
            "condicion_pago"
        )

        if not razon_social:
            raise ValueError(
                "La razón social es obligatoria."
            )

        if len(razon_social) < 3:
            raise ValueError(
                "La razón social debe tener "
                "al menos 3 caracteres."
            )

        if len(cuit) != 11:
            raise ValueError(
                "El CUIT debe contener exactamente "
                "11 números."
            )

        if not email:
            raise ValueError(
                "El correo electrónico es obligatorio."
            )

        patron_email = (
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        )

        if not re.match(
            patron_email,
            email
        ):
            raise ValueError(
                "Debe ingresar un correo electrónico válido."
            )

        try:
            condicion_pago = int(
                condicion_pago_texto
            )

        except (TypeError, ValueError) as error:
            raise ValueError(
                "La condición de pago debe ser numérica."
            ) from error

        if (
            condicion_pago
            not in cls.CONDICIONES_PAGO_VALIDAS
        ):
            raise ValueError(
                "La condición de pago debe ser de "
                "15, 30, 45 o 60 días."
            )

        return {
            "razon_social": razon_social,
            "cuit": cuit,
            "email": email,
            "telefono": telefono,
            "direccion": direccion,
            "condicion_pago": condicion_pago
        }

    @classmethod
    def registrar_proveedor(
        cls,
        datos: dict
    ):
        """
        Valida y registra un proveedor nuevo.
        """

        datos_validados = cls.validar_datos(
            datos
        )

        proveedor_existente = (
            ProveedorModel.buscar_por_cuit(
                datos_validados["cuit"]
            )
        )

        if proveedor_existente:
            raise ValueError(
                "Ya existe un proveedor registrado "
                "con ese CUIT."
            )

        return ProveedorModel.crear_proveedor(
            datos_validados
        )

    @staticmethod
    def obtener_proveedores() -> list:
        """
        Obtiene todos los proveedores.
        """

        return ProveedorModel.listar_todos()

    @staticmethod
    def obtener_proveedor_por_id(
        proveedor_id: str
    ):
        """
        Obtiene un proveedor por su identificador.
        """

        if not proveedor_id:
            raise ValueError(
                "Debe indicar un proveedor."
            )

        proveedor = ProveedorModel.buscar_por_id(
            str(proveedor_id)
        )

        if proveedor is None:
            raise ValueError(
                "El proveedor solicitado no existe."
            )

        return proveedor

    @classmethod
    def actualizar_proveedor(
        cls,
        proveedor_id: str,
        datos: dict
    ) -> None:
        """
        Valida y actualiza los datos de un proveedor.
        """

        proveedor_actual = (
            cls.obtener_proveedor_por_id(
                proveedor_id
            )
        )

        datos_validados = cls.validar_datos(
            datos
        )

        proveedor_mismo_cuit = (
            ProveedorModel.buscar_por_cuit(
                datos_validados["cuit"]
            )
        )

        if (
            proveedor_mismo_cuit
            and proveedor_mismo_cuit["_id"]
            != proveedor_actual["_id"]
        ):
            raise ValueError(
                "Ya existe otro proveedor registrado "
                "con ese CUIT."
            )

        actualizado = (
            ProveedorModel.actualizar_proveedor(
                str(proveedor_id),
                datos_validados
            )
        )

        if not actualizado:
            raise ValueError(
                "No fue posible actualizar el proveedor."
            )

    @classmethod
    def cambiar_estado(
        cls,
        proveedor_id: str,
        nuevo_estado: str
    ) -> None:
        """
        Activa o desactiva un proveedor.
        """

        if not proveedor_id:
            raise ValueError(
                "Debe indicar un proveedor."
            )

        nuevo_estado = str(
            nuevo_estado
        ).strip().lower()

        if nuevo_estado not in cls.ESTADOS_VALIDOS:
            raise ValueError(
                "El estado indicado no es válido."
            )

        proveedor = ProveedorModel.buscar_por_id(
            str(proveedor_id)
        )

        if proveedor is None:
            raise ValueError(
                "El proveedor solicitado no existe."
            )

        if proveedor.get("estado") == nuevo_estado:
            return

        actualizado = ProveedorModel.cambiar_estado(
            str(proveedor_id),
            nuevo_estado
        )

        if not actualizado:
            raise ValueError(
                "No fue posible modificar el estado."
            )
