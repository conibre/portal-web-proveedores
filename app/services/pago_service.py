from datetime import datetime, timezone

from app.models.pago_model import PagoModel
from app.models.factura_model import FacturaModel
from app.services.factura_service import FacturaService
from app.services.proveedor_service import ProveedorService


class PagoService:

    MEDIOS_PAGO_VALIDOS = {
        "transferencia",
        "cheque",
        "efectivo",
        "tarjeta",
        "otro"
    }

    @staticmethod
    def _obtener_texto(
        datos: dict,
        campo: str
    ) -> str:
        """Obtiene y normaliza un campo de texto."""

        valor = datos.get(campo, "")

        if valor is None:
            return ""

        return str(valor).strip()

    @classmethod
    def validar_datos(
        cls,
        datos: dict
    ) -> dict:
        """Valida los datos necesarios para registrar un pago."""

        if not isinstance(datos, dict):
            raise ValueError(
                "Los datos del pago no son válidos."
            )

        factura_id = cls._obtener_texto(
            datos,
            "factura_id"
        )

        fecha_pago = cls._obtener_texto(
            datos,
            "fecha_pago"
        )

        medio_pago = cls._obtener_texto(
            datos,
            "medio_pago"
        ).lower()

        importe_texto = cls._obtener_texto(
            datos,
            "importe"
        )

        referencia = cls._obtener_texto(
            datos,
            "referencia"
        )

        observaciones = cls._obtener_texto(
            datos,
            "observaciones"
        )

        if not factura_id:
            raise ValueError(
                "Debe seleccionar una factura."
            )

        if not fecha_pago:
            raise ValueError(
                "Debe ingresar la fecha de pago."
            )

        try:
            fecha_objeto = datetime.strptime(
                fecha_pago,
                "%Y-%m-%d"
            )

        except ValueError as error:
            raise ValueError(
                "La fecha de pago no es válida."
            ) from error

        if fecha_objeto.date() > datetime.now().date():
            raise ValueError(
                "La fecha de pago no puede ser futura."
            )

        if not medio_pago:
            raise ValueError(
                "Debe seleccionar el medio de pago."
            )

        if medio_pago not in cls.MEDIOS_PAGO_VALIDOS:
            raise ValueError(
                "El medio de pago seleccionado no es válido."
            )

        try:
            importe = float(
                importe_texto.replace(",", ".")
            )

        except (TypeError, ValueError) as error:
            raise ValueError(
                "El importe ingresado no es válido."
            ) from error

        if importe <= 0:
            raise ValueError(
                "El importe debe ser mayor que cero."
            )

        return {
            "factura_id": factura_id,
            "fecha_pago": fecha_pago,
            "medio_pago": medio_pago,
            "importe": round(importe, 2),
            "referencia": referencia,
            "observaciones": observaciones
        }

    @classmethod
    def registrar_pago(
        cls,
        datos: dict
    ):
        """
        Registra un pago completo y cambia
        la factura automáticamente a pagada.
        """

        datos_validados = cls.validar_datos(
            datos
        )

        factura = FacturaModel.buscar_por_id(
            datos_validados["factura_id"]
        )

        if factura is None:
            raise ValueError(
                "La factura seleccionada no existe."
            )

        if factura.get("estado") == "pagada":
            raise ValueError(
                "La factura seleccionada ya fue pagada."
            )

        try:
            importe_factura = round(
                float(factura.get("importe", 0)),
                2
            )

        except (TypeError, ValueError) as error:
            raise ValueError(
                "La factura tiene un importe inválido."
            ) from error

        if datos_validados["importe"] != importe_factura:
            raise ValueError(
                "El importe del pago debe coincidir con "
                "el importe total de la factura."
            )

        proveedor_id = factura.get(
            "proveedor_id"
        )

        proveedor = None

        if proveedor_id:
            try:
                proveedor = (
                    ProveedorService
                    .obtener_proveedor_por_id(
                        str(proveedor_id)
                    )
                )

            except ValueError:
                proveedor = None

        numero_factura = factura.get(
            "numero",
            factura.get(
                "numero_factura",
                "Sin número"
            )
        )

        proveedor_nombre = (
            proveedor.get("razon_social")
            if proveedor
            else "Proveedor no disponible"
        )

        pago = {
            "factura_id": str(
                factura["_id"]
            ),
            "numero_factura": numero_factura,
            "proveedor_id": (
                str(proveedor_id)
                if proveedor_id
                else ""
            ),
            "proveedor_nombre": proveedor_nombre,
            "fecha_pago": datos_validados[
                "fecha_pago"
            ],
            "importe": datos_validados[
                "importe"
            ],
            "moneda": factura.get(
                "moneda",
                "ARS"
            ),
            "medio_pago": datos_validados[
                "medio_pago"
            ],
            "referencia": datos_validados[
                "referencia"
            ],
            "observaciones": datos_validados[
                "observaciones"
            ],
            "fecha_alta": datetime.now(
                timezone.utc
            )
        }

        pago_id = PagoModel.crear(
            pago
        )

        FacturaService.cambiar_estado(
            datos_validados["factura_id"],
            "pagada"
        )

        pago["_id"] = pago_id

        return pago

    @classmethod
    def obtener_pagos(cls) -> list:
        """Obtiene todos los pagos registrados."""

        return PagoModel.listar_todos()

    @classmethod
    def obtener_pago_por_id(
        cls,
        pago_id: str
    ):
        """Busca un pago y valida que exista."""

        if not pago_id:
            raise ValueError(
                "Debe indicar un pago."
            )

        pago = PagoModel.buscar_por_id(
            str(pago_id)
        )

        if pago is None:
            raise ValueError(
                "El pago solicitado no existe."
            )

        return pago
