# Autor: Gabriel Vasconcelos Lima Gomes
import sqlite3

from werkzeug.security import generate_password_hash


def conectar():
    conexao = sqlite3.connect("biblioteca.db")
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_banco():
    conexao = conectar()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS autores (
            -- Autor: Gabriel Vasconcelos Lima Gomes
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            nacionalidade TEXT
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY,
            titulo TEXT NOT NULL,
            ano INTEGER,
            autor_id INTEGER NOT NULL,
            FOREIGN KEY (autor_id) REFERENCES autores (id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            email TEXT UNIQUE,
            senha TEXT NOT NULL,
            perfil TEXT CHECK (perfil IN ('usuario', 'administrador'))
        )
    """)

    # Cria um administrador para os testes, se ainda não existir
    conexao.execute(
        "INSERT OR IGNORE INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
        ("Administrador", "admin@teste.com",
         generate_password_hash("admin123"), "administrador")
    )

    conexao.commit()
    conexao.close()
