# Importando o FastApi e o modelo BaseModel do Pydantic para validação de dados
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Boolean, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from fastapi.responses import FileResponse


#Variável para iniciar o FastAPI
app = FastAPI()

#Base declarativa moderna
class Base(DeclarativeBase):
    pass

# Configurando o banco de dados
DATABASE_URL = "sqlite:///./tarefas.db" # Arquivo local SQLite
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Cria sessão para interagir com o banco
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Modelo de tabela no banco de dados
class TarefaDB(Base):
    __tablename__ = "tarefas" # nome da tabela
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    descricao = Column(String, nullable=True)
    concluida = Column(Boolean, default=False)

# Cria a tabela no banco de dados caso ela não exista
Base.metadata.create_all(bind=engine)

# Modelo Pydantic para entrada/saída
class Tarefa(BaseModel):
    titulo: str
    descricao: str | None = None
    concluida: bool = False


# ENDPOINT para eliminar o favicon
@app.get("/favicon.ico")
def favicon():
    return FileResponse("favicon.ico")


@app.get("/")
def raiz():
    return {"mensagem": "API de tarefas funiconando!"}

# CREATE - Criando
@app.post("/tarefas")
def criar_tarefa(tarefa: Tarefa):
    db = SessionLocal()
    nova = TarefaDB(**tarefa.model_dump()) # Converte Pydantic para SQLalchemy e já utiliza o método novo "model_dum()"
    db.add(nova)
    db.commit() # Salva mudanças
    db.refresh(nova) # Atualiza o banco de dados com id gerado
    return nova

#READ - Lendo todos os tipos
@app.get("/tarefas")
def listar_tarefas():
    db = SessionLocal()
    return db.query(TarefaDB).all()

# READ - Lendo um tipo específico
@app.get("/tarefas/{id}")
def bsucar_tarefas(id: int):
    db = SessionLocal()
    tarefa = db.query(TarefaDB).filter(TarefaDB.id == id).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa

# UPDATE - Atualiza informações no banco de dados
@app.put("/tarefas/{id}")
def atualiza_tarefa(id: int, tarefa: Tarefa):
    db = SessionLocal()
    tarefa_db = db.query(TarefaDB).filter(TarefaDB.id == id).first()
    if not tarefa_db:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    for key, value in tarefa.model_dump().items():
        setattr(tarefa_db, key, value)
    db.commit()
    db.refresh(tarefa_db)
    return tarefa_db

# DELETE - Apaga as informações no banco de dados
@app.delete("/tarefas/{id}")
def deletar_tarefa(id: int):
    db = SessionLocal()
    tarefa = db.query(TarefaDB).filter(TarefaDB.id == id).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    db.delete(tarefa)
    db.commit()
    return {"mensagem": "Tarefa deletada com sucesso"}