from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from app.routes.auth_routes import login_requerido
from app.routes.proveedor_routes import administrador_requerido
from app.services.factura_service import FacturaService
from app.services.proveedor_service import ProveedorService


factura_bp = Blueprint(
    "facturas",
    __name__,
    url_prefix="/facturas"
)


@factura_bp.route("/")
@login_requerido
def listado():
    """
    Muestra todas las facturas al administrador
    y solamente las propias al proveedor.
    """

    try:
        rol = session.get("rol")
        resumen = None

        if rol == "administrador":
            facturas = (
                FacturaService.obtener_facturas()
            )

        elif rol == "proveedor":
            proveedor_id = session.get(
                "proveedor_id"
            )

            if not proveedor_id:
                raise ValueError(
                    "El usuario no tiene un proveedor asociado."
                )

            facturas = (
                FacturaService
                .obtener_facturas_por_proveedor(
                    proveedor_id
                )
            )

            resumen = (
                FacturaService
                .obtener_resumen_proveedor(
                    proveedor_id
                )
            )

        else:
            raise ValueError(
                "El rol del usuario no es válido."
            )

        return render_template(
            "facturas/listado.html",
            facturas=facturas,
            resumen=resumen
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )


@factura_bp.route(
    "/nueva",
    methods=["GET", "POST"]
)
@administrador_requerido
def nueva():
    """
    Muestra el formulario y registra
    una nueva factura.
    """

    proveedores = [
        proveedor
        for proveedor in (
            ProveedorService.obtener_proveedores()
        )
        if proveedor.get("estado") == "activo"
    ]

    if request.method == "POST":
        try:
            FacturaService.registrar_factura(
                request.form.to_dict()
            )

            flash(
                "Factura registrada correctamente.",
                "success"
            )

            return redirect(
                url_for("facturas.listado")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "facturas/formulario.html",
        proveedores=proveedores
    )


@factura_bp.route(
    "/<factura_id>/estado/<nuevo_estado>",
    methods=["POST"]
)
@administrador_requerido
def cambiar_estado(
    factura_id,
    nuevo_estado
):
    """
    Cambia el estado de una factura.
    """

    try:
        FacturaService.cambiar_estado(
            factura_id,
            nuevo_estado
        )

        mensajes = {
            "pagada": (
                "Factura marcada como pagada."
            ),
            "pendiente": (
                "Factura marcada como pendiente."
            )
        }

        flash(
            mensajes[nuevo_estado],
            "success"
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

    return redirect(
        url_for("facturas.listado")
    )
