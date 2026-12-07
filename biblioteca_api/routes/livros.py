# Autor: Gabriel Vasconcelos Lima Gomes
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from database import conectar
from routes.auth import eh_admin
from routes.autores import buscar_autor

livros_bp = Blueprint("livros", __name__)

# JOIN para trazer os dados do autor junto com o livro
SQL_LIVROS = """
    SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
           autores.nome AS autor_nome,
           autores.nacionalidade AS autor_nacionalidade
    FROM livros
    JOIN autores ON livros.autor_id = autores.id
"""


def buscar_livro(id):
    conexao = conectar()
    livro = conexao.execute(SQL_LIVROS + " WHERE livros.id = ?", (id,)).fetchone()
    conexao.close()
    return livro


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar()
    livros = conexao.execute(SQL_LIVROS).fetchall()
    conexao.close()
    return jsonify([dict(livro) for livro in livros]), 200


@livros_bp.route("/livros/<int:id>", methods=["GET"])
def consultar_livro(id):
    livro = buscar_livro(id)

    if livro is None:
        return jsonify({"erro": "Livro não encontrado"}), 404

    return jsonify(dict(livro)), 200


@livros_bp.route("/livros", methods=["POST"])
@jwt_required()
def cadastrar_livro():
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    dados = request.get_json(silent=True) or {}

    if not dados.get("titulo") or not dados.get("autor_id"):
        return jsonify({"erro": "Título e autor_id são obrigatórios"}), 400

    if buscar_autor(dados["autor_id"]) is None:
        return jsonify({"erro": "O autor informado não existe"}), 400

    conexao = conectar()
    cursor = conexao.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (dados["titulo"], dados.get("ano"), dados["autor_id"])
    )
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Livro cadastrado", "id": cursor.lastrowid}), 201


@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@jwt_required()
def atualizar_livro(id):
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    if buscar_livro(id) is None:
        return jsonify({"erro": "Livro não encontrado"}), 404

    dados = request.get_json(silent=True) or {}

    if not dados.get("titulo") or not dados.get("autor_id"):
        return jsonify({"erro": "Título e autor_id são obrigatórios"}), 400

    if buscar_autor(dados["autor_id"]) is None:
        return jsonify({"erro": "O autor informado não existe"}), 400

    conexao = conectar()
    conexao.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (dados["titulo"], dados.get("ano"), dados["autor_id"], id)
    )
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Livro atualizado"}), 200


@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@jwt_required()
def excluir_livro(id):
    if not eh_admin():
        return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403

    if buscar_livro(id) is None:
        return jsonify({"erro": "Livro não encontrado"}), 404

    conexao = conectar()
    conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Livro excluído"}), 200
