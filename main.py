from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from database import criar_tabelas, obter_conexao


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_tabelas()
    yield


app = FastAPI(title="API Lista de Tarefas", lifespan=lifespan)


class TarefaCriar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    titulo: str = Field(min_length=1, max_length=100)
    descricao: Optional[str] = Field(default=None, max_length=500)


class TarefaAtualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    titulo: Optional[str] = Field(default=None, min_length=1, max_length=100)
    descricao: Optional[str] = Field(default=None, max_length=500)
    concluida: Optional[bool] = None 


@app.get("/")
def inicio():
    return {"mensagem": "A minha API está a funcionar!"}


# CREATE: criar uma tarefa
@app.post("/tarefas", status_code=201)
def criar_tarefa(tarefa: TarefaCriar):
    conexao = obter_conexao()
    cursor = conexao.execute(
        "INSERT INTO tarefas (titulo, descricao) VALUES (?, ?)",
        (tarefa.titulo, tarefa.descricao),
    )
    conexao.commit()
    linha = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    conexao.close()
    return dict(linha)


# READ: listar todas as tarefas
@app.get("/tarefas")
def listar_tarefas():
    conexao = obter_conexao()
    linhas = conexao.execute("SELECT * FROM tarefas").fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]


# READ: obter uma tarefa pelo id
@app.get("/tarefas/{tarefa_id}")
def obter_tarefa(tarefa_id: int):
    conexao = obter_conexao()
    linha = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)
    ).fetchone()
    conexao.close()
    if linha is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return dict(linha)


# UPDATE: atualizar uma tarefa
@app.patch("/tarefas/{tarefa_id}")
def atualizar_tarefa(tarefa_id: int, tarefa: TarefaAtualizar):

    dados = tarefa.model_dump(exclude_unset=True)

    if not dados:
        raise HTTPException(
            status_code=400, detail="Envia pelo menos um campo para atualizar"
        )

    for campo in ("titulo:", "concluida"):
        if campo in dados and dados[campo] is None:
            raise HTTPException(
                status_code=422, detail=f"O campo '{campo}' não pode ser nulo"
            )

    conexao = obter_conexao()
    atual = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)
    ).fetchone()
    if atual is None:
        conexao.close()
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")

    
    titulo = dados.get("titulo", atual["titulo"])
    descricao = dados.get("descricao", atual["descricao"])
    concluida = dados.get("concluida", bool(atual["concluida"]))

    conexao.execute(
        "UPDATE tarefas SET titulo = ?, descricao = ?, concluida = ? WHERE id = ?",
        (titulo, descricao, int(concluida), tarefa_id),
    )
    conexao.commit()
    linha = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)
    ).fetchone()
    conexao.close()
    return dict(linha)


# DELETE: apagar uma tarefa
@app.delete("/tarefas/{tarefa_id}", status_code=204)
def apagar_tarefa(tarefa_id: int):
    conexao = obter_conexao()
    cursor = conexao.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
    conexao.commit()
    apagadas = cursor.rowcount
    conexao.close()
    if apagadas == 0:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")