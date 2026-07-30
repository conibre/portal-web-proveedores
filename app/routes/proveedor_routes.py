from functools import wraps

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
from app.services.proveedor_service import ProveedorService


proveedor_bp = Blueprint(
    "proveedores",
    __name__,
    url_prefix="/proveedores"
)


def administrador_requerido(funcion):
    """
    Permite el acceso únicamente
    a usuarios administradores.
    """

    @wraps(funcion)
    @login_requerido
    def envoltura(*args, **kwargs):

        if session.get("rol") != "administrador":
            flash(
                "No posee permisos para acceder a este módulo.",
                "danger"
            )

            return redirect(
                url_for("auth.dashboard")
            )

        return funcion(*args, **kwargs)

    return envoltura


@proveedor_bp.route("/")
@administrador_requerido
def listado():
    """
    Muestra todos los proveedores registrados.
    """

    try:
        proveedores = (
            ProveedorService.obtener_proveedores()
        )

        return render_template(
            "proveedores/listado.html",
            proveedores=proveedores
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )


@proveedor_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)
@administrador_requerido
def nuevo():
    """
    Muestra el formulario y registra
    un nuevo proveedor.
    """

    if request.method == "POST":
        try:
            ProveedorService.registrar_proveedor(
                request.form.to_dict()
            )

            flash(
                "Proveedor registrado correctamente.",
                "success"
            )

            return redirect(
                url_for("proveedores.listado")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "proveedores/formulario.html"
    )


@proveedor_bp.route(
    "/<proveedor_id>/editar",
    methods=["GET", "POST"]
)
@administrador_requerido
def editar(proveedor_id):
    """
    Muestra y procesa el formulario
    de edición de un proveedor.
    """

    try:
        proveedor = (
            ProveedorService.obtener_proveedor_por_id(
                proveedor_id
            )
        )

        if request.method == "POST":
            ProveedorService.actualizar_proveedor(
                proveedor_id,
                request.form.to_dict()
            )

            flash(
                "Proveedor actualizado correctamente.",
                "success"
            )

            return redirect(
                url_for("proveedores.listado")
            )

        return render_template(
            "proveedores/formulario.html",
            proveedor=proveedor,
            modo_edicion=True
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("proveedores.listado")
        )


@proveedor_bp.route(
    "/<proveedor_id>/estado/<nuevo_estado>",
    methods=["POST"]
)
@administrador_requerido
def cambiar_estado(
    proveedor_id,
    nuevo_estado
):
    """
    Activa o desactiva un proveedor.
    """

    try:
        ProveedorService.cambiar_estado(
            proveedor_id,
            nuevo_estado
        )

        mensajes = {
            "activo": (
                "Proveedor activado correctamente."
            ),
            "inactivo": (
                "Proveedor desactivado correctamente."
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
        url_for("proveedores.listado")
    )
