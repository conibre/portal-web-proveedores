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

from app.models.usuario_model import UsuarioModel
from app.services.auth_service import AuthService
from app.services.factura_service import FacturaService
from app.services.proveedor_service import ProveedorService


auth_bp = Blueprint(
    "auth",
    __name__
)


def login_requerido(funcion):
    """
    Permite el acceso únicamente a usuarios
    que tengan una sesión válida y estén activos.
    """

    @wraps(funcion)
    def envoltura(*args, **kwargs):

        usuario_id = session.get(
            "usuario_id"
        )

        if not usuario_id:
            flash(
                "Debe iniciar sesión para acceder.",
                "warning"
            )

            return redirect(
                url_for("auth.login")
            )

        usuario = UsuarioModel.buscar_por_id(
            usuario_id
        )

        if usuario is None:
            session.clear()

            flash(
                "La sesión ya no es válida.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        if usuario.get("estado") != "activo":
            session.clear()

            flash(
                "El usuario se encuentra inactivo.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        return funcion(*args, **kwargs)

    return envoltura


@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():
    """
    Muestra el formulario e inicia
    una nueva sesión de usuario.
    """

    if session.get("usuario_id"):
        return redirect(
            url_for("auth.dashboard")
        )

    if request.method == "POST":

        nombre_usuario = request.form.get(
            "nombre_usuario",
            ""
        )

        password = request.form.get(
            "password",
            ""
        )

        try:
            usuario = AuthService.autenticar(
                nombre_usuario,
                password
            )

            if usuario is None:
                raise ValueError(
                    "Usuario o contraseña incorrectos."
                )

            rol = usuario.get(
                "rol"
            )

            if rol not in {
                "administrador",
                "proveedor"
            }:
                raise ValueError(
                    "El usuario tiene un rol inválido."
                )

            proveedor_id = None

            if rol == "proveedor":
                proveedor_id = usuario.get(
                    "proveedor_id"
                )

                if not proveedor_id:
                    raise ValueError(
                        "El usuario proveedor no tiene "
                        "un proveedor asociado."
                    )

                proveedor = (
                    ProveedorService
                    .obtener_proveedor_por_id(
                        str(proveedor_id)
                    )
                )

                if proveedor.get("estado") != "activo":
                    raise ValueError(
                        "El proveedor asociado "
                        "se encuentra inactivo."
                    )

            session.clear()

            session["usuario_id"] = str(
                usuario["_id"]
            )

            session["nombre_usuario"] = (
                usuario.get(
                    "nombre_usuario",
                    ""
                )
            )

            session["rol"] = rol

            if rol == "proveedor":
                session["proveedor_id"] = str(
                    proveedor_id
                )

            flash(
                "Sesión iniciada correctamente.",
                "success"
            )

            return redirect(
                url_for("auth.dashboard")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "login.html"
    )


@auth_bp.route("/dashboard")
@login_requerido
def dashboard():
    """
    Muestra el panel correspondiente
    al rol del usuario autenticado.
    """

    usuario = UsuarioModel.buscar_por_id(
        session.get("usuario_id")
    )

    if usuario is None:
        session.clear()

        flash(
            "La sesión ya no es válida.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    proveedor = None
    resumen = None

    rol = usuario.get(
        "rol"
    )

    session["nombre_usuario"] = usuario.get(
        "nombre_usuario",
        ""
    )

    session["rol"] = rol

    if rol == "proveedor":

        proveedor_id = usuario.get(
            "proveedor_id"
        )

        if not proveedor_id:
            session.clear()

            flash(
                "El usuario proveedor no tiene "
                "un proveedor asociado.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

        try:
            proveedor = (
                ProveedorService
                .obtener_proveedor_por_id(
                    str(proveedor_id)
                )
            )

            if proveedor.get("estado") != "activo":
                raise ValueError(
                    "El proveedor asociado "
                    "se encuentra inactivo."
                )

            session["proveedor_id"] = str(
                proveedor_id
            )

            resumen = (
                FacturaService
                .obtener_resumen_proveedor(
                    str(proveedor_id)
                )
            )

        except ValueError as error:
            session.clear()

            flash(
                str(error),
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

    elif rol == "administrador":
        session.pop(
            "proveedor_id",
            None
        )

    else:
        session.clear()

        flash(
            "El usuario tiene un rol inválido.",
            "danger"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "dashboard.html",
        usuario=usuario,
        proveedor=proveedor,
        resumen=resumen
    )


@auth_bp.route("/logout")
def logout():
    """
    Cierra la sesión actual.
    """

    session.clear()

    flash(
        "La sesión se cerró correctamente.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )
