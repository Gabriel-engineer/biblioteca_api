# Autor: Gabriel Vasconcelos Lima Gomes
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from database import conectar
from routes.auth import eh_admin

autores_bp = Blueprint("autores", __name__)


def buscar_autor(id):
    conexao = conectar()
    autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    conexao.close()
    return autor


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar()
    autores = conexao.execute("SELECT * FROM autores").fetchall()
    conexao.close()
    return jsonify([dict(autor) for autor in autores]), 200


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def consultar_autor(id):
    autor = buscar_autor(id)

    if autor is None:
        return jsonify({"erro": "Autor não encontrado"}), 404

    return jsonify(dict(autor)), 200


@autores_bp.route("/autores", methods=["POST"])
@jwt_required()
def cadastrar_autor():
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    dados = request.get_json(silent=True) or {}

    if not dados.get("nome"):
        return jsonify({"erro": "O nome é obrigatório"}), 400

    conexao = conectar()
    cursor = conexao.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (dados["nome"], dados.get("nacionalidade"))
    )
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Autor cadastrado", "id": cursor.lastrowid}), 201


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@jwt_required()
def atualizar_autor(id):
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    if buscar_autor(id) is None:
        return jsonify({"erro": "Autor não encontrado"}), 404

    dados = request.get_json(silent=True) or {}

    if not dados.get("nome"):
        return jsonify({"erro": "O nome é obrigatório"}), 400

    conexao = conectar()
    conexao.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (dados["nome"], dados.get("nacionalidade"), id)
    )
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Autor atualizado"}), 200


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@jwt_required()
def excluir_autor(id):
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    if buscar_autor(id) is None:
        return jsonify({"erro": "Autor não encontrado"}), 404

    conexao = conectar()
    livro = conexao.execute("SELECT * FROM livros WHERE autor_id = ?", (id,)).fetchone()

    if livro:
        conexao.close()
        return jsonify({"erro": "Este autor possui livros cadastrados"}), 409

    conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Autor excluído"}), 200
