# API REST de Biblioteca

**Autor:** Gabriel Vasconcelos Lima Gomes

API com Python, Flask, SQLite e JWT, organizada em Blueprints.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

A API fica em `http://127.0.0.1:5000`. Na primeira execução é criado o administrador de teste `admin@teste.com` / `admin123` (apenas para uso local).

## Rotas

| Método | Endpoint | Acesso |
|---|---|---|
| GET | `/autores`, `/autores/<id>` | Público |
| POST, PUT, DELETE | `/autores`, `/autores/<id>` | Administrador |
| GET | `/livros`, `/livros/<id>` | Público |
| POST, PUT, DELETE | `/livros`, `/livros/<id>` | Administrador |
| POST | `/cadastro`, `/login` | Público |
| GET | `/perfil` | Autenticado |

Rotas protegidas usam o cabeçalho `Authorization: Bearer <token>`.

## Exemplos de corpo

```json
{"nome": "Machado de Assis", "nacionalidade": "Brasileiro"}
{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}
{"nome": "Maria", "email": "maria@teste.com", "senha": "senha123"}
```

## Respostas

Todas em JSON. Erros vêm no formato `{"erro": "mensagem"}`.

Códigos usados: 200, 201, 400, 401, 403, 404, 405, 409 e 500.

## Decisões de segurança

- Senhas armazenadas com `generate_password_hash()`.
- `/cadastro` cria somente usuários comuns; o administrador de teste é criado em `database.py`.
- Consultas SQL parametrizadas.
- Autor com livros não pode ser excluído (409).

## Testes

Importe `postman_collection.json` no Postman, com o servidor rodando, e execute a coleção na ordem (Run collection). Ela cobre os 16 cenários obrigatórios, com sucesso e erro.

O cenário 10 cadastra um e-mail fixo. Para repetir a coleção, apague `biblioteca.db` e inicie a API novamente.
