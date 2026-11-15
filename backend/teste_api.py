"""Teste rápido da API com um banco temporário. Rode com: python backend/teste_api.py"""
import os
import sqlite3
import tempfile
from datetime import date, timedelta

pasta = tempfile.mkdtemp()
os.environ["AGRO_DATABASE"] = os.path.join(pasta, "teste.db")

from app import app  # noqa: E402  (o banco é criado ao importar)

AMANHA = (date.today() + timedelta(days=1)).isoformat()


def cadastrar(cliente, nome, email, tipo):
    return cliente.post("/api/cadastro", json={
        "nome": nome, "email": email, "tipo": tipo, "cidade": "Uberaba/MG", "senha": "senha-de-teste-123"})


def main():
    comercio, produtor, consumidor = app.test_client(), app.test_client(), app.test_client()

    assert comercio.get("/").status_code == 200
    produtos = comercio.get("/api/produtos").get_json()
    assert len(produtos) == 6
    ovos = next(p for p in produtos if p["nome"] == "Ovos caipira")
    assert ovos["regraVenda"] == "Todo o Brasil"

    assert cadastrar(comercio, "Loja Teste", "loja@exemplo.com", "comercio").status_code == 201
    assert cadastrar(produtor, "Sítio Teste", "sitio@exemplo.com", "produtor").status_code == 201
    assert cadastrar(consumidor, "Cliente Teste", "cliente@exemplo.com", "consumidor").status_code == 201
    assert cadastrar(app.test_client(), "Repetido", "loja@exemplo.com", "comercio").status_code == 409
    resposta = app.test_client().post("/api/cadastro", json={
        "nome": "Sem UF", "email": "semuf@exemplo.com", "tipo": "consumidor", "cidade": "Uberaba", "senha": "senha-de-teste-123"})
    assert resposta.status_code == 400 and "Cidade/UF" in resposta.get_json()["erro"]

    # login traz o tipo verdadeiro da conta
    novo = app.test_client()
    assert novo.post("/api/entrar", json={"email": "sitio@exemplo.com", "senha": "errada-123456"}).status_code == 401
    assert novo.post("/api/entrar", json={"email": "sitio@exemplo.com", "senha": "senha-de-teste-123"}).get_json()["usuario"]["tipo"] == "produtor"

    # pedido de produto e andamento da simulação
    pedido = consumidor.post("/api/propostas", json={
        "produtoId": ovos["id"], "quantidade": 2, "valorUnit": 14, "data": AMANHA, "transporte": "A combinar", "pagamento": "Pix"})
    assert pedido.status_code == 201
    pedido = pedido.get_json()
    assert pedido["simulada"] and pedido["total"] == 28
    assert consumidor.patch(f"/api/propostas/{pedido['id']}", json={"status": "Aceita"}).get_json()["status"] == "Aceita"
    assert produtor.patch(f"/api/propostas/{pedido['id']}", json={"status": "Aceita"}).status_code == 404

    # encomendas: só comércio publica, só produtor propõe, só o dono aceita
    nova = {"titulo": "Tomate para molho", "categoria": "Hortaliças", "quantidade": "50 kg", "cidade": "Uberaba/MG", "prazo": AMANHA}
    assert consumidor.post("/api/encomendas", json=nova).status_code == 403
    assert app.test_client().post("/api/encomendas", json=nova).status_code == 401
    encomenda = comercio.post("/api/encomendas", json=nova)
    assert encomenda.status_code == 201
    encomenda = encomenda.get_json()

    oferta = {"valorUnit": 5.2, "quantidade": 50, "data": AMANHA, "mensagem": "Colho na véspera."}
    assert comercio.post(f"/api/encomendas/{encomenda['id']}/propostas", json=oferta).status_code == 403
    proposta = produtor.post(f"/api/encomendas/{encomenda['id']}/propostas", json=oferta).get_json()
    assert proposta["simulada"] is False
    assert produtor.patch(f"/api/propostas/{proposta['id']}", json={"status": "Aceita"}).status_code == 403

    minhas = comercio.get("/api/encomendas/minhas").get_json()
    assert minhas[0]["ofertas"][0]["produtor"] == "Sítio Teste"
    assert consumidor.get("/api/encomendas/minhas").status_code == 403
    assert comercio.post(f"/api/encomendas/{encomenda['id']}/aceitar/{proposta['id']}").get_json()["ok"]
    fechada = next(e for e in comercio.get("/api/encomendas").get_json() if e["id"] == encomenda["id"])
    assert fechada["status"] == "Fechada" and fechada["propostas"] == 1
    status = next(p for p in produtor.get("/api/propostas").get_json() if p["id"] == proposta["id"])["status"]
    assert status == "Aceita"
    assert produtor.post(f"/api/encomendas/{encomenda['id']}/propostas", json=oferta).status_code == 409

    # perguntas e resposta simulada
    pergunta = consumidor.post("/api/perguntas", json={"produtor": "Sítio Boa Vista", "assunto": "Ovos caipira", "texto": "Entregam no sábado?"})
    assert pergunta.status_code == 201
    assert consumidor.patch(f"/api/perguntas/{pergunta.get_json()['id']}", json={"resposta": "Sim!"}).status_code == 200

    # a senha fica guardada só como hash
    conexao = sqlite3.connect(os.environ["AGRO_DATABASE"])
    hashes = [linha[0] for linha in conexao.execute("SELECT senha_hash FROM usuario")]
    assert all("senha-de-teste-123" not in h and h.startswith(("scrypt:", "pbkdf2:")) for h in hashes)
    conexao.close()

    assert consumidor.post("/api/sair").get_json()["ok"]
    assert consumidor.get("/api/eu").get_json()["usuario"] is None
    print("Todos os testes da API passaram.")


if __name__ == "__main__":
    main()
