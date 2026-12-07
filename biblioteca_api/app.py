# Autor: Gabriel Vasconcelos Lima Gomes
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from database import criar_banco
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "chave-secreta-do-trabalho-da-biblioteca"
jwt = JWTManager(app)

app.register_blueprint(auth_bp)
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)


# Tratamento de erros
@app.errorhandler(404)
def nao_encontrado(erro):
    return jsonify({"erro": "Rota não encontrada"}), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return jsonify({"erro": "Método não permitido"}), 405


@app.errorhandler(500)
def erro_interno(erro):
    return jsonify({"erro": "Erro interno do servidor"}), 500


@jwt.unauthorized_loader
def sem_token(motivo):
    return jsonify({"erro": "Token não informado"}), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"erro": "Token inválido"}), 401


@jwt.expired_token_loader
def token_expirado(cabecalho, dados):
    return jsonify({"erro": "Token expirado"}), 401


criar_banco()

if __name__ == "__main__":
    app.run()
