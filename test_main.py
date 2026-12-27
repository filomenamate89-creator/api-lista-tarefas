import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # cada teste usa uma base de dados nova e temporária
    monkeypatch.setattr(database, "NOME_BD", str(tmp_path / "teste.db"))
    with TestClient(app) as cliente:  # o "with" corre o criar_tabelas()
        yield cliente


def test_criar_e_listar(client):
    resposta = client.post("/tarefas", json={"titulo": "Estudar"})
    assert resposta.status_code == 201

    tarefas = client.get("/tarefas").json()
    assert len(tarefas) == 1
    assert tarefas[0]["titulo"] == "Estudar"


def test_apagar(client):
    tarefa = client.post("/tarefas", json={"titulo": "Apagar-me"}).json()

    assert client.delete(f"/tarefas/{tarefa['id']}").status_code == 204
    assert client.get(f"/tarefas/{tarefa['id']}").status_code == 404


def test_titulo_vazio(client):
    resposta = client.post("/tarefas", json={"titulo": "   "})
    assert resposta.status_code == 422


def test_titulo_nulo_na_atualizacao(client):
    tarefa = client.post("/tarefas", json={"titulo": "Estudar"}).json()

    resposta = client.patch(f"/tarefas/{tarefa['id']}", json={"titulo": None})
    assert resposta.status_code == 422