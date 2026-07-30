from getpass import getpass

from app import create_app
from app.services.auth_service import AuthService


app = create_app()


with app.app_context():
    print("Creación del administrador inicial")
    print("---------------------------------")

    nombre_usuario = input(
        "Nombre de usuario: "
    ).strip()

    email = input(
        "Correo electrónico: "
    ).strip()

    password = getpass(
        "Contraseña: "
    )

    confirmacion = getpass(
        "Repita la contraseña: "
    )

    if password != confirmacion:
        raise ValueError(
            "Las contraseñas no coinciden."
        )

    usuario_id = AuthService.crear_administrador_inicial(
        nombre_usuario,
        email,
        password
    )

    print(
        f"Administrador disponible con ID: {usuario_id}"
    )
