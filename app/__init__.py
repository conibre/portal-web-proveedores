import os

from dotenv import load_dotenv
from flask import Flask, redirect, url_for

from app.database.mongo import conectar_mongodb
from app.models.proveedor_model import ProveedorModel
from app.models.usuario_model import UsuarioModel
from app.routes.auth_routes import auth_bp
from app.routes.factura_routes import factura_bp
from app.routes.pago_routes import pago_bp
from app.routes.proveedor_routes import proveedor_bp
from app.routes.usuario_routes import usuario_bp


def create_app() -> Flask:
    """
    Crea y configura la aplicación Flask.
    """

    load_dotenv()

    app = Flask(__name__)

    secret_key = os.getenv(
        "SECRET_KEY"
    )

    if not secret_key:
        raise ValueError(
            "No se encontró SECRET_KEY "
            "en el archivo .env"
        )

    app.config.update(
        SECRET_KEY=secret_key,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax"
    )

    entorno = os.getenv(
        "FLASK_ENV",
        "development"
    ).strip().lower()

    app.config["SESSION_COOKIE_SECURE"] = (
        entorno == "production"
    )

    try:
        app.db = conectar_mongodb()

        print(
            "Conexión con MongoDB "
            "realizada correctamente."
        )

    except Exception as error:
        print(
            "Error al conectar con MongoDB: "
            f"{error}"
        )

        raise

    app.register_blueprint(
        auth_bp
    )

    app.register_blueprint(
        proveedor_bp
    )

    app.register_blueprint(
        factura_bp
    )

    app.register_blueprint(
        usuario_bp
    )

    app.register_blueprint(
        pago_bp
    )

    with app.app_context():
        UsuarioModel.crear_indices()
        ProveedorModel.crear_indices()

    @app.route("/")
    def inicio():
        """
        Redirige a la pantalla de acceso.
        """

        return redirect(
            url_for("auth.login")
        )

    return app
