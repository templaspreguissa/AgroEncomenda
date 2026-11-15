"""Backend do AgroEncomenda (Flask + SQLite).

Serve o site da pasta src/ e uma API JSON em /api. Para rodar:

    pip install -r backend/requirements.txt
    python backend/app.py

e abra http://127.0.0.1:5000.
"""
import os
import re
import secrets
import sqlite3
from datetime import date, datetime
from functools import wraps
from pathlib import Path

from flask import Flask, g, jsonify, request, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

PASTA_BACKEND = Path(__file__).resolve().parent
PASTA_SITE = PASTA_BACKEND.parent / "src"

TIPOS = {"consumidor", "produtor", "comercio"}
STATUS_SIMULADOS = {"Pendente", "Aceita", "Pagamento combinado", "A caminho", "Entregue", "Recusada"}
FORMATO_CIDADE = re.compile(r"^.+/[A-Za-z]{2}$")

# Mesmos dados de demonstração do script.js (usados para semear o banco)
PRODUTORES = [
    ("Sítio Boa Vista", "Uberaba/MG", "Orgânico (declarado)", "Retirada|Entrega|Feira"),
    ("Fazenda Santa Clara", "Conceição das Alagoas/MG", "Convencional", "Entrega|A combinar"),
    ("Queijaria Serra Azul", "Sacramento/MG", "Artesanal", "Retirada|Envio"),
]
PRODUTOS = [
    ("Frutas — Na safra (jun. a out.)", "Morango", 12.00, "bandeja", None, None, 60, "Uberaba/MG", "Sítio Boa Vista", 0, "Todo o Brasil", None),
    ("Ovos — O ano todo", "Ovos caipira", 14.00, "dúzia", 10.50, 10, 80, "Uberaba/MG", "Sítio Boa Vista", 1, "Todo o Brasil", "SIF 012"),
    ("Hortaliças — O ano todo", "Tomate italiano", 7.90, "kg", 5.50, 20, 150, "Uberaba/MG", "Sítio Boa Vista", 0, "Todo o Brasil", None),
    ("Hortaliças — O ano todo", "Alface crespa", 3.50, "maço", 2.40, 50, 200, "Uberaba/MG", "Sítio Boa Vista", 0, "Todo o Brasil", None),
    ("Bebidas — O ano todo", "Café torrado e moído 500g", 32.00, "pacote", 24.00, 20, 400, "Conceição das Alagoas/MG", "Fazenda Santa Clara", 0, "Todo o Brasil", None),
    ("Queijos e laticínios — O ano todo", "Queijo minas artesanal", 48.00, "kg", 36.00, 5, 120, "Sacramento/MG", "Queijaria Serra Azul", 1, "Todo o Brasil", "ARTE 0001"),
]
ENCOMENDAS = [
    ("Alface crespa toda semana", "Hortaliças", "300 maços", "Uberaba/MG", "27 out. 2026", "Rita — Mercado Bom Preço"),
]

app = Flask(__name__, static_folder=str(PASTA_SITE), static_url_path="")
app.config.update(
    SECRET_KEY=os.environ.get("AGRO_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    DATABASE=os.environ.get("AGRO_DATABASE") or str(PASTA_BACKEND / "agro.db"),
)


# ---------- banco ----------

def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def fechar_db(_erro=None):
    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


def criar_banco():
    """Cria as tabelas e, se o banco estiver vazio, carrega os dados de demonstração."""
    with app.app_context():
        conexao = db()
        conexao.executescript((PASTA_BACKEND / "schema.sql").read_text(encoding="utf-8"))
        if conexao.execute("SELECT COUNT(*) FROM produtor").fetchone()[0]:
            return
        with conexao:
            conexao.executemany("INSERT INTO produtor (nome, cidade, tipo, formas) VALUES (?, ?, ?, ?)", PRODUTORES)
            ids = {linha["nome"]: linha["id"] for linha in conexao.execute("SELECT id, nome FROM produtor")}
            conexao.executemany(
                """INSERT INTO produto (categoria, nome, preco_consumidor, unidade, preco_loja, min_loja, quantidade,
                                        local, produtor_id, data, inspecao, regra_venda, registro)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '7 out. 2026', ?, ?, ?)""",
                [p[:8] + (ids[p[8]],) + p[9:] for p in PRODUTOS],
            )
            conexao.executemany(
                "INSERT INTO encomenda (titulo, categoria, quantidade, cidade, prazo, comprador) VALUES (?, ?, ?, ?, ?, ?)",
                ENCOMENDAS,
            )


# ---------- utilidades ----------

def erro(mensagem, codigo=400):
    return jsonify(erro=mensagem), codigo


def dados():
    return request.get_json(silent=True) or {}


def usuario_atual():
    uid = session.get("uid")
    if uid is None:
        return None
    return db().execute("SELECT id, nome, email, tipo, cidade FROM usuario WHERE id = ?", (uid,)).fetchone()


def login_obrigatorio(*tipos):
    """Exige sessão; se `tipos` for informado, só esses tipos de conta podem usar a rota."""
    def decorador(funcao):
        @wraps(funcao)
        def envoltorio(*args, **kwargs):
            usuario = usuario_atual()
            if usuario is None:
                return erro("Entre na sua conta para continuar.", 401)
            if tipos and usuario["tipo"] not in tipos:
                return erro("Sua conta não pode fazer isso.", 403)
            g.usuario = usuario
            return funcao(*args, **kwargs)
        return envoltorio
    return decorador


def hoje_br():
    return date.today().strftime("%d/%m/%Y")


def data_br(texto):
    """'2026-11-20' -> '20/11/2026'. Devolve None se a data for inválida."""
    try:
        return datetime.strptime(texto, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return None


def numero(valor):
    try:
        resultado = float(valor)
    except (TypeError, ValueError):
        return None
    return resultado if resultado > 0 else None


def usuario_json(linha):
    return {"id": linha["id"], "nome": linha["nome"], "email": linha["email"], "tipo": linha["tipo"],
            "cidade": linha["cidade"]}


def produto_json(linha):
    return {
        "id": linha["id"], "categoria": linha["categoria"], "nome": linha["nome"],
        "precoConsumidor": linha["preco_consumidor"], "unidade": linha["unidade"],
        "precoLoja": linha["preco_loja"], "minLoja": linha["min_loja"], "quantidade": linha["quantidade"],
        "local": linha["local"], "produtor": linha["produtor"], "data": linha["data"],
        "inspecao": bool(linha["inspecao"]), "regraVenda": linha["regra_venda"], "registro": linha["registro"],
    }


def encomenda_json(linha):
    return {
        "id": linha["id"], "titulo": linha["titulo"], "categoria": linha["categoria"],
        "quantidade": linha["quantidade"], "cidade": linha["cidade"], "prazo": linha["prazo"],
        "comprador": linha["comprador"], "status": linha["status"], "propostas": linha["propostas"],
        "donoId": linha["dono_id"],
    }


def proposta_json(linha):
    return {
        "id": linha["id"], "encomendaId": linha["encomenda_id"], "produto": linha["produto"],
        "produtor": linha["produtor"], "quantidade": linha["quantidade"], "valorUnit": linha["valor_unit"],
        "total": linha["total"], "data": linha["data"], "transporte": linha["transporte"],
        "pagamento": linha["pagamento"], "mensagem": linha["mensagem"], "status": linha["status"],
        "dataEnvio": linha["data_envio"],
        # Pedidos de produto e propostas para encomendas de demonstração têm resposta simulada no navegador
        "simulada": bool(linha["simulada"]),
    }


SELECT_PROPOSTA = """
    SELECT p.*, (p.encomenda_id IS NULL OR e.dono_id IS NULL) AS simulada
      FROM proposta p LEFT JOIN encomenda e ON e.id = p.encomenda_id
"""
SELECT_ENCOMENDA = """
    SELECT e.*, (SELECT COUNT(*) FROM proposta p WHERE p.encomenda_id = e.id) AS propostas FROM encomenda e
"""


# ---------- site ----------

@app.get("/")
def inicio():
    return send_from_directory(PASTA_SITE, "index.html")


# ---------- catálogo ----------

@app.get("/api/produtos")
def listar_produtos():
    linhas = db().execute(
        "SELECT p.*, r.nome AS produtor FROM produto p JOIN produtor r ON r.id = p.produtor_id ORDER BY p.id"
    )
    return jsonify([produto_json(linha) for linha in linhas])


@app.get("/api/produtores")
def listar_produtores():
    linhas = db().execute(
        "SELECT r.*, (SELECT COUNT(*) FROM produto p WHERE p.produtor_id = r.id) AS total FROM produtor r ORDER BY r.id"
    )
    return jsonify([{"id": linha["id"], "nome": linha["nome"], "cidade": linha["cidade"], "tipo": linha["tipo"],
                     "produtos": linha["total"], "formas": linha["formas"].split("|")} for linha in linhas])


@app.get("/api/encomendas")
def listar_encomendas():
    linhas = db().execute(SELECT_ENCOMENDA + " ORDER BY e.status = 'Fechada', e.id DESC")
    return jsonify([encomenda_json(linha) for linha in linhas])


# ---------- conta ----------

@app.post("/api/cadastro")
def cadastrar():
    d = dados()
    nome = str(d.get("nome", "")).strip()
    email = str(d.get("email", "")).strip().lower()
    tipo = d.get("tipo")
    cidade = str(d.get("cidade", "")).strip()
    senha = str(d.get("senha", ""))
    if len(nome) < 2:
        return erro("Digite seu nome completo.")
    if "@" not in email or "." not in email.split("@")[-1]:
        return erro("Digite um e-mail válido.")
    if tipo not in TIPOS:
        return erro("Escolha se você é consumidor, produtor ou comércio.")
    if not FORMATO_CIDADE.match(cidade):
        return erro("Informe o município no formato Cidade/UF, por exemplo Uberaba/MG.")
    if len(senha) < 8:
        return erro("Use pelo menos 8 caracteres na senha.")
    try:
        with db() as conexao:
            cursor = conexao.execute(
                "INSERT INTO usuario (nome, email, senha_hash, tipo, cidade) VALUES (?, ?, ?, ?, ?)",
                (nome, email, generate_password_hash(senha), tipo, cidade),
            )
    except sqlite3.IntegrityError:
        return erro("Já existe uma conta com esse e-mail.", 409)
    session.clear()
    session["uid"] = cursor.lastrowid
    return jsonify(usuario=usuario_json(usuario_atual())), 201


@app.post("/api/entrar")
def entrar():
    d = dados()
    linha = db().execute(
        "SELECT * FROM usuario WHERE email = ?", (str(d.get("email", "")).strip().lower(),)
    ).fetchone()
    if linha is None or not check_password_hash(linha["senha_hash"], str(d.get("senha", ""))):
        return erro("E-mail ou senha incorretos.", 401)
    session.clear()
    session["uid"] = linha["id"]
    return jsonify(usuario=usuario_json(linha))


@app.post("/api/sair")
def sair():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/eu")
def eu():
    usuario = usuario_atual()
    return jsonify(usuario=usuario_json(usuario) if usuario else None)


# ---------- pedidos e propostas ----------

@app.get("/api/propostas")
@login_obrigatorio()
def minhas_propostas():
    linhas = db().execute(SELECT_PROPOSTA + " WHERE p.usuario_id = ? ORDER BY p.id DESC", (g.usuario["id"],))
    return jsonify([proposta_json(linha) for linha in linhas])


@app.post("/api/propostas")
@login_obrigatorio()
def fazer_pedido():
    d = dados()
    produto = db().execute(
        "SELECT p.*, r.nome AS produtor FROM produto p JOIN produtor r ON r.id = p.produtor_id WHERE p.id = ?",
        (d.get("produtoId"),),
    ).fetchone()
    if produto is None:
        return erro("Produto não encontrado.", 404)
    quantidade, valor, data = numero(d.get("quantidade")), numero(d.get("valorUnit")), data_br(d.get("data"))
    if quantidade is None or quantidade > produto["quantidade"]:
        return erro(f"O produtor tem {produto['quantidade']} {produto['unidade']} disponíveis.")
    if valor is None:
        return erro("Informe o valor oferecido.")
    if data is None:
        return erro("Escolha a data de entrega ou retirada.")
    with db() as conexao:
        cursor = conexao.execute(
            """INSERT INTO proposta (usuario_id, produto, produtor, quantidade, valor_unit, total, data, transporte,
                                     pagamento, data_envio) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (g.usuario["id"], produto["nome"], produto["produtor"], f"{quantidade:g} {produto['unidade']}", valor,
             quantidade * valor, data, d.get("transporte"), d.get("pagamento"), hoje_br()),
        )
    return jsonify(buscar_proposta(cursor.lastrowid)), 201


def buscar_proposta(proposta_id):
    return proposta_json(db().execute(SELECT_PROPOSTA + " WHERE p.id = ?", (proposta_id,)).fetchone())


@app.patch("/api/propostas/<int:proposta_id>")
@login_obrigatorio()
def atualizar_status(proposta_id):
    """Guarda o andamento da simulação. Só vale para propostas com resposta simulada."""
    linha = db().execute(SELECT_PROPOSTA + " WHERE p.id = ? AND p.usuario_id = ?",
                         (proposta_id, g.usuario["id"])).fetchone()
    if linha is None:
        return erro("Proposta não encontrada.", 404)
    if not linha["simulada"]:
        return erro("Quem decide esta proposta é o comprador da encomenda.", 403)
    status = dados().get("status")
    if status not in STATUS_SIMULADOS:
        return erro("Status inválido.")
    with db() as conexao:
        conexao.execute("UPDATE proposta SET status = ? WHERE id = ?", (status, proposta_id))
    return jsonify(buscar_proposta(proposta_id))


# ---------- perguntas ----------

@app.get("/api/perguntas")
@login_obrigatorio()
def minhas_perguntas():
    linhas = db().execute("SELECT * FROM pergunta WHERE usuario_id = ? ORDER BY id DESC", (g.usuario["id"],))
    return jsonify([pergunta_json(linha) for linha in linhas])


def pergunta_json(linha):
    return {"id": linha["id"], "produtor": linha["produtor"], "assunto": linha["assunto"], "texto": linha["texto"],
            "resposta": linha["resposta"], "dataEnvio": linha["data_envio"]}


@app.post("/api/perguntas")
@login_obrigatorio()
def perguntar():
    d = dados()
    texto = str(d.get("texto", "")).strip()
    produtor = str(d.get("produtor", "")).strip()
    if len(texto) < 5:
        return erro("Escreva um pouco mais para o produtor entender.")
    if not db().execute("SELECT 1 FROM produtor WHERE nome = ?", (produtor,)).fetchone():
        return erro("Produtor não encontrado.", 404)
    with db() as conexao:
        cursor = conexao.execute(
            "INSERT INTO pergunta (usuario_id, produtor, assunto, texto, data_envio) VALUES (?, ?, ?, ?, ?)",
            (g.usuario["id"], produtor, str(d.get("assunto") or "Assunto geral")[:120], texto[:2000], hoje_br()),
        )
    return jsonify(pergunta_json(db().execute("SELECT * FROM pergunta WHERE id = ?", (cursor.lastrowid,)).fetchone())), 201


@app.patch("/api/perguntas/<int:pergunta_id>")
@login_obrigatorio()
def guardar_resposta(pergunta_id):
    """Guarda a resposta simulada do produtor (gerada no navegador)."""
    resposta = str(dados().get("resposta", "")).strip()[:1000]
    with db() as conexao:
        alterou = conexao.execute(
            "UPDATE pergunta SET resposta = ? WHERE id = ? AND usuario_id = ? AND resposta IS NULL",
            (resposta, pergunta_id, g.usuario["id"]),
        ).rowcount
    return (jsonify(ok=True), 200) if alterou else erro("Pergunta não encontrada.", 404)


# ---------- encomendas ----------

@app.post("/api/encomendas")
@login_obrigatorio("comercio")
def publicar_encomenda():
    d = dados()
    titulo = str(d.get("titulo", "")).strip()
    categoria = str(d.get("categoria", "")).strip()
    quantidade = str(d.get("quantidade", "")).strip()
    cidade = str(d.get("cidade", "")).strip()
    prazo = data_br(d.get("prazo"))
    if len(titulo) < 3:
        return erro("Dê um título para a encomenda.")
    if not categoria:
        return erro("Escolha a categoria.")
    if not quantidade:
        return erro("Informe a quantidade, por exemplo 300 maços.")
    if not FORMATO_CIDADE.match(cidade):
        return erro("Informe a cidade de entrega no formato Cidade/UF.")
    if prazo is None or d.get("prazo") < date.today().isoformat():
        return erro("Escolha um prazo a partir de hoje.")
    with db() as conexao:
        cursor = conexao.execute(
            """INSERT INTO encomenda (titulo, categoria, quantidade, cidade, prazo, comprador, dono_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (titulo[:120], categoria[:60], quantidade[:60], cidade[:80], prazo, g.usuario["nome"], g.usuario["id"]),
        )
    return jsonify(encomenda_json(db().execute(SELECT_ENCOMENDA + " WHERE e.id = ?", (cursor.lastrowid,)).fetchone())), 201


@app.post("/api/encomendas/<int:encomenda_id>/propostas")
@login_obrigatorio("produtor")
def propor_para_encomenda(encomenda_id):
    encomenda = db().execute("SELECT * FROM encomenda WHERE id = ?", (encomenda_id,)).fetchone()
    if encomenda is None:
        return erro("Encomenda não encontrada.", 404)
    if encomenda["status"] != "Aberta":
        return erro("Esta encomenda já foi fechada.", 409)
    d = dados()
    valor, quantidade, data = numero(d.get("valorUnit")), numero(d.get("quantidade")), data_br(d.get("data"))
    if valor is None:
        return erro("Informe seu preço por unidade.")
    if quantidade is None:
        return erro("Informe a quantidade.")
    if data is None:
        return erro("Escolha a data da primeira entrega.")
    with db() as conexao:
        cursor = conexao.execute(
            """INSERT INTO proposta (usuario_id, encomenda_id, produto, produtor, quantidade, valor_unit, total, data,
                                     pagamento, mensagem, data_envio) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pix', ?, ?)""",
            (g.usuario["id"], encomenda_id, encomenda["titulo"], encomenda["comprador"], f"{quantidade:g}", valor,
             quantidade * valor, data, str(d.get("mensagem") or "")[:1000], hoje_br()),
        )
    return jsonify(buscar_proposta(cursor.lastrowid)), 201


@app.get("/api/encomendas/minhas")
@login_obrigatorio("comercio")
def minhas_encomendas():
    encomendas = db().execute(SELECT_ENCOMENDA + " WHERE e.dono_id = ? ORDER BY e.id DESC", (g.usuario["id"],))
    resultado = []
    for encomenda in encomendas:
        item = encomenda_json(encomenda)
        item["ofertas"] = [
            {"id": linha["id"], "produtor": linha["autor"], "cidade": linha["cidade"], "quantidade": linha["quantidade"],
             "valorUnit": linha["valor_unit"], "total": linha["total"], "data": linha["data"],
             "mensagem": linha["mensagem"], "status": linha["status"]}
            for linha in db().execute(
                """SELECT p.*, u.nome AS autor, u.cidade FROM proposta p JOIN usuario u ON u.id = p.usuario_id
                    WHERE p.encomenda_id = ? ORDER BY p.id""", (encomenda["id"],))
        ]
        resultado.append(item)
    return jsonify(resultado)


@app.post("/api/encomendas/<int:encomenda_id>/aceitar/<int:proposta_id>")
@login_obrigatorio("comercio")
def aceitar_proposta(encomenda_id, proposta_id):
    with db() as conexao:
        encomenda = conexao.execute("SELECT * FROM encomenda WHERE id = ? AND dono_id = ?",
                                    (encomenda_id, g.usuario["id"])).fetchone()
        if encomenda is None:
            return erro("Encomenda não encontrada.", 404)
        if encomenda["status"] != "Aberta":
            return erro("Esta encomenda já foi fechada.", 409)
        aceitou = conexao.execute(
            "UPDATE proposta SET status = 'Aceita' WHERE id = ? AND encomenda_id = ? AND status = 'Pendente'",
            (proposta_id, encomenda_id),
        ).rowcount
        if not aceitou:
            return erro("Proposta não encontrada.", 404)
        conexao.execute("UPDATE proposta SET status = 'Recusada' WHERE encomenda_id = ? AND id != ? AND status = 'Pendente'",
                        (encomenda_id, proposta_id))
        conexao.execute("UPDATE encomenda SET status = 'Fechada' WHERE id = ?", (encomenda_id,))
    return jsonify(ok=True)


criar_banco()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
