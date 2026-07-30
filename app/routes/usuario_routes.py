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
from app.services.proveedor_service import (
    ProveedorService
)
from app.services.usuario_service import (
    UsuarioService
)


usuario_bp = Blueprint(
    "usuarios",
    __name__,
    url_prefix="/usuarios"
)


@usuario_bp.route("/")
@administrador_requerido
def listado():
    """
    Muestra todos los usuarios registrados.
    """

    try:
        usuarios = (
            UsuarioService.obtener_usuarios()
        )

        return render_template(
            "usuarios/listado.html",
            usuarios=usuarios
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("auth.dashboard")
        )


@usuario_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)
@administrador_requerido
def nuevo():
    """
    Muestra el formulario y registra
    un nuevo usuario.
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
            UsuarioService.registrar_usuario(
                request.form.to_dict()
            )

            flash(
                "Usuario registrado correctamente.",
                "success"
            )

            return redirect(
                url_for("usuarios.listado")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "usuarios/formulario.html",
        proveedores=proveedores
    )


@usuario_bp.route(
    "/<usuario_id>/editar",
    methods=["GET", "POST"]
)
@administrador_requerido
def editar(usuario_id):
    """
    Muestra y procesa el formulario
    de edición de un usuario.
    """

    try:
        usuario = (
            UsuarioService.obtener_usuario_por_id(
                usuario_id
            )
        )

        proveedores = (
            ProveedorService.obtener_proveedores()
        )

        if request.method == "POST":
            UsuarioService.actualizar_usuario(
                usuario_id,
                request.form.to_dict()
            )

            flash(
                "Usuario actualizado correctamente.",
                "success"
            )

            return redirect(
                url_for("usuarios.listado")
            )

        return render_template(
            "usuarios/formulario.html",
            usuario=usuario,
            proveedores=proveedores,
            modo_edicion=True
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("usuarios.listado")
        )


@usuario_bp.route(
    "/<usuario_id>/estado/<nuevo_estado>",
    methods=["POST"]
)
@administrador_requerido
def cambiar_estado(
    usuario_id,
    nuevo_estado
):
    """
    Activa o desactiva un usuario.
    """

    try:
        nuevo_estado = str(
            nuevo_estado
        ).strip().lower()

        UsuarioService.cambiar_estado(
            usuario_id,
            nuevo_estado
        )

        mensajes = {
            "activo": (
                "Usuario activado correctamente."
            ),
            "inactivo": (
                "Usuario desactivado correctamente."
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
        url_for("usuarios.listado")
    )


@usuario_bp.route(
    "/<usuario_id>/password",
    methods=["GET", "POST"]
)
@administrador_requerido
def cambiar_password(usuario_id):
    """
    Muestra el formulario y modifica
    la contraseña de un usuario.
    """

    try:
        usuario = (
            UsuarioService.obtener_usuario_por_id(
                usuario_id
            )
        )

    except ValueError as error:
        flash(
            str(error),
            "danger"
        )

        return redirect(
            url_for("usuarios.listado")
        )

    if request.method == "POST":
        try:
            nueva_password = request.form.get(
                "password",
                ""
            )

            confirmar_password = request.form.get(
                "confirmar_password",
                ""
            )

            if nueva_password != confirmar_password:
                raise ValueError(
                    "Las contraseñas ingresadas "
                    "no coinciden."
                )

            UsuarioService.cambiar_password(
                usuario_id,
                nueva_password
            )

            flash(
                "Contraseña modificada correctamente.",
                "success"
            )

            return redirect(
                url_for("usuarios.listado")
            )

        except ValueError as error:
            flash(
                str(error),
                "danger"
            )

    return render_template(
        "usuarios/cambiar_password.html",
        usuario=usuario
    )
