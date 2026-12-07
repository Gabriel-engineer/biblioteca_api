# Autor: Gabriel Vasconcelos Lima Gomes
import sqlite3

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import conectar

auth_bp = Blueprint("auth", __name__)


def buscar_usuario_logado():
    conexao = conectar()
    usuario = conexao.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (get_jwt_identity(),)
    ).fetchone()
    conexao.close()
    return usuario


def eh_admin():
    usuario = buscar_usuario_logado()
    return usuario is not None and usuario["perfil"] == "administrador"


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")

    if not nome or not email or not senha:
        return jsonify({"erro": "Nome, email e senha são obrigatórios"}), 400

    conexao = conectar()
    try:
        # Quem se cadastra pela API é sempre usuário comum
        conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), "usuario")
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        return jsonify({"erro": "Email já cadastrado"}), 409
    finally:
        conexao.close()

    return jsonify({"mensagem": "Usuário cadastrado"}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha:
        return jsonify({"erro": "Email e senha são obrigatórios"}), 400

    conexao = conectar()
    usuario = conexao.execute(
        "SELECT * FROM usuarios WHERE email = ?", (email,)
    ).fetchone()
    conexao.close()

    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Email ou senha incorretos"}), 401

    token = create_access_token(identity=str(usuario["id"]))
    return jsonify({"token": token}), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario = buscar_usuario_logado()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado"}), 404

    return jsonify(dict(usuario)), 200
