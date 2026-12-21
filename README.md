# API Lista de Tarefas

API REST para gerir tarefas, feita com Python, FastAPI e SQLite.

## Funcionalidades
- Criar, listar, consultar, atualizar e apagar tarefas
- Validação de dados e respostas de erro claras

## Como executar
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```
Documentação interativa em http://127.0.0.1:8000/docs

## Endpoints
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | /tarefas | Criar tarefa |
| GET | /tarefas | Listar tarefas |
| GET | /tarefas/{id} | Ver uma tarefa |
| PATCH | /tarefas/{id} | Atualizar tarefa |
| DELETE | /tarefas/{id} | Apagar tarefa |