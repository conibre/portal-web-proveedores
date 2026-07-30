from datetime import datetime

from app.models.factura_model import FacturaModel
from app.models.proveedor_model import ProveedorModel


class FacturaService:

    ESTADOS_VALIDOS = {
        "pendiente",
        "pagada"
    }

    MONEDAS_VALIDAS = {
        "ARS",
        "USD"
    }

    @staticmethod
    def _obtener_texto(
        datos: dict,
        campo: str
    ) -> str:
        """
        Obtiene un valor del diccionario
        y lo convierte en texto limpio.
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
        datos: dict
    ) -> dict:
        """Valida y normaliza los datos de la factura."""

        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos de la factura no son válidos."
            )

        numero = cls._obtener_texto(
            datos,
            "numero"
        )

        proveedor_id = cls._obtener_texto(
            datos,
            "proveedor_id"
        )

        fecha = cls._obtener_texto(
            datos,
            "fecha"
        )

        vencimiento = cls._obtener_texto(
            datos,
            "vencimiento"
        )

        importe_texto = cls._obtener_texto(
            datos,
            "importe"
        )

        moneda = cls._obtener_texto(
            datos,
            "moneda"
        ).upper()

        tipo_cambio_texto = cls._obtener_texto(
            datos,
            "tipo_cambio"
        )

        observaciones = cls._obtener_texto(
            datos,
            "observaciones"
        )

        if not numero:
            raise ValueError(
                "El número de factura es obligatorio."
            )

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
                "No se pueden registrar facturas "
                "para un proveedor inactivo."
            )

        try:
            fecha_objeto = datetime.strptime(
                fecha,
                "%Y-%m-%d"
            )

        except (ValueError, TypeError) as error:
            raise ValueError(
                "La fecha de la factura no es válida."
            ) from error

        try:
            vencimiento_objeto = datetime.strptime(
                vencimiento,
                "%Y-%m-%d"
            )

        except (ValueError, TypeError) as error:
            raise ValueError(
                "La fecha de vencimiento no es válida."
            ) from error

        if vencimiento_objeto < fecha_objeto:
            raise ValueError(
                "La fecha de vencimiento no puede ser "
                "anterior a la fecha de la factura."
            )

        try:
            importe = float(
                importe_texto.replace(
                    ",",
                    "."
                )
            )

        except (ValueError, TypeError) as error:
            raise ValueError(
                "El importe debe ser numérico."
            ) from error

        if importe <= 0:
            raise ValueError(
                "El importe debe ser mayor que cero."
            )

        if moneda not in cls.MONEDAS_VALIDAS:
            raise ValueError(
                "La moneda debe ser ARS o USD."
            )

        tipo_cambio = None

        if moneda == "USD":
            try:
                tipo_cambio = float(
                    tipo_cambio_texto.replace(
                        ",",
                        "."
                    )
                )

            except (ValueError, TypeError) as error:
                raise ValueError(
                    "Debe ingresar un tipo de cambio válido."
                ) from error

            if tipo_cambio <= 0:
                raise ValueError(
                    "El tipo de cambio debe ser mayor que cero."
                )

        return {
            "numero": numero,
            "proveedor_id": proveedor_id,
            "fecha": fecha,
            "vencimiento": vencimiento,
            "importe": round(
                importe,
                2
            ),
            "moneda": moneda,
            "tipo_cambio": (
                round(tipo_cambio, 4)
                if tipo_cambio is not None
                else None
            ),
            "observaciones": observaciones
        }

    @classmethod
    def registrar_factura(
        cls,
        datos: dict
    ):
        """Valida y registra una factura."""

        datos_validados = cls.validar_datos(
            datos
        )

        factura_existente = (
            FacturaModel.buscar_por_numero_y_proveedor(
                datos_validados["numero"],
                datos_validados["proveedor_id"]
            )
        )

        if factura_existente:
            raise ValueError(
                "Ya existe una factura con ese número "
                "para el proveedor seleccionado."
            )

        return FacturaModel.crear_factura(
            datos_validados
        )

    @staticmethod
    def preparar_facturas(
        facturas: list
    ) -> list:
        """
        Agrega los datos necesarios para mostrar
        las facturas en pantalla.
        """

        hoy = datetime.now().date()

        for factura in facturas:
            proveedor_id = factura.get(
                "proveedor_id"
            )

            proveedor = None

            if proveedor_id:
                proveedor = ProveedorModel.buscar_por_id(
                    str(proveedor_id)
                )

            factura["proveedor"] = proveedor

            moneda = factura.get(
                "moneda",
                "ARS"
            )

            importe = factura.get(
                "importe",
                0
            )

            try:
                importe = float(
                    importe
                )

            except (ValueError, TypeError):
                importe = 0

            tipo_cambio = factura.get(
                "tipo_cambio"
            )

            if moneda == "USD":
                try:
                    tipo_cambio = float(
                        tipo_cambio
                    )

                except (ValueError, TypeError):
                    tipo_cambio = 0

                factura["total_ars"] = round(
                    importe * tipo_cambio,
                    2
                )

            else:
                factura["total_ars"] = round(
                    importe,
                    2
                )

            estado = factura.get(
                "estado",
                "pendiente"
            )

            if estado == "pagada":
                factura["estado_visual"] = "pagada"
                continue

            vencimiento_texto = factura.get(
                "vencimiento"
            )

            try:
                vencimiento_fecha = datetime.strptime(
                    vencimiento_texto,
                    "%Y-%m-%d"
                ).date()

            except (ValueError, TypeError):
                factura["estado_visual"] = "pendiente"
                continue

            if vencimiento_fecha < hoy:
                factura["estado_visual"] = "vencida"

            else:
                factura["estado_visual"] = "pendiente"

        return facturas

    @classmethod
    def obtener_facturas(cls) -> list:
        """
        Obtiene todas las facturas para
        el usuario administrador.
        """

        facturas = FacturaModel.listar_todas()

        return cls.preparar_facturas(
            facturas
        )

    @classmethod
    def obtener_facturas_por_proveedor(
        cls,
        proveedor_id: str
    ) -> list:
        """
        Obtiene solamente las facturas
        pertenecientes a un proveedor.
        """

        if not proveedor_id:
            raise ValueError(
                "No se indicó el proveedor asociado."
            )

        proveedor = ProveedorModel.buscar_por_id(
            str(proveedor_id)
        )

        if proveedor is None:
            raise ValueError(
                "El proveedor asociado al usuario "
                "no existe."
            )

        facturas = FacturaModel.listar_por_proveedor(
            str(proveedor_id)
        )

        return cls.preparar_facturas(
            facturas
        )

    @classmethod
    def obtener_resumen_proveedor(
        cls,
        proveedor_id: str
    ) -> dict:
        """
        Calcula cantidades y deuda pendiente
        de un proveedor.
        """

        facturas = cls.obtener_facturas_por_proveedor(
            proveedor_id
        )

        resumen = {
            "pendientes": 0,
            "vencidas": 0,
            "pagadas": 0,
            "total_pendiente_ars": 0,
            "total_pendiente_usd": 0
        }

        for factura in facturas:
            estado_visual = factura.get(
                "estado_visual"
            )

            if estado_visual == "pagada":
                resumen["pagadas"] += 1
                continue

            if estado_visual == "vencida":
                resumen["vencidas"] += 1

            else:
                resumen["pendientes"] += 1

            importe = factura.get(
                "importe",
                0
            )

            try:
                importe = float(
                    importe
                )

            except (ValueError, TypeError):
                importe = 0

            if factura.get("moneda") == "ARS":
                resumen["total_pendiente_ars"] += importe

            elif factura.get("moneda") == "USD":
                resumen["total_pendiente_usd"] += importe

        resumen["total_pendiente_ars"] = round(
            resumen["total_pendiente_ars"],
            2
        )

        resumen["total_pendiente_usd"] = round(
            resumen["total_pendiente_usd"],
            2
        )

        return resumen

    @staticmethod
    def obtener_factura_por_id(
        factura_id: str
    ):
        """Busca una factura y valida que exista."""

        if not factura_id:
            raise ValueError(
                "Debe indicar una factura."
            )

        factura = FacturaModel.buscar_por_id(
            str(factura_id)
        )

        if factura is None:
            raise ValueError(
                "La factura solicitada no existe."
            )

        return factura

    @classmethod
    def cambiar_estado(
        cls,
        factura_id: str,
        nuevo_estado: str
    ) -> None:
        """Cambia una factura entre pendiente y pagada."""

        nuevo_estado = str(
            nuevo_estado
        ).lower().strip()

        if nuevo_estado not in cls.ESTADOS_VALIDOS:
            raise ValueError(
                "El estado indicado no es válido."
            )

        factura = cls.obtener_factura_por_id(
            factura_id
        )

        if factura.get("estado") == nuevo_estado:
            return

        actualizado = FacturaModel.cambiar_estado(
            factura_id,
            nuevo_estado
        )

        if not actualizado:
            raise ValueError(
                "No fue posible modificar el estado "
                "de la factura."
            )
