from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from bancodados import criar_banco
from routers import metas, transacoes, criar_login
from routers import carros, carros_custos_fixos, carros_manutencao, carros_media

app = FastAPI(title="Nexus")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

criar_banco()

app.include_router(metas.router)
app.include_router(transacoes.router)
app.include_router(criar_login.router)
app.include_router(carros.router)
app.include_router(carros_manutencao.router)
app.include_router(carros_custos_fixos.router)
app.include_router(carros_media.router)

@app.api_route("/", methods=["GET", "HEAD", "POST"])
def raiz():
    return {"status": "API rodando 100%!"}

@app.api_route("/health", methods=["GET", "HEAD", "POST"])
def health_check():
    return {"status": "ok"}
