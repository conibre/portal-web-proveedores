from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from app.routes.proveedor_routes import (
    administrador_requerido
)
from app.services.factura_service import (
    FacturaService
)
from app.services.pago_service import (
    PagoService
)


pago_bp = Blueprint(
    "pagos",
    __name__,
    url_prefix="/pagos"
)


@pago_bp.route("/")
@administrador_requerido
def listado():
    """
    Muestra todos los pagos registrados.
    """
    try:
        pagos = PagoService.obtener_pagos()

        return render_template(
            "pagos/listado.html",
            pagos=pagos
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )


@pago_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)
@administrador_requerido
def nuevo():
    """
    Muestra el formulario y registra
    un nuevo pago.
    """
    facturas = [
        factura
        for factura in (
            FacturaService.obtener_facturas()
        )
        if factura.get("estado") != "pagada"
    ]

    if request.method == "POST":
        try:
            PagoService.registrar_pago(
                request.form.to_dict()
            )

            flash(
                "Pago registrado correctamente.",
                "success"
            )

            return redirect(
                url_for("pagos.listado")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "pagos/formulario.html",
        facturas=facturas
    )
