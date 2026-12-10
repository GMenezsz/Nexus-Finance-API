from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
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


# Erro inesperado no servidor (500): sem isto a resposta sai sem as permissões de CORS e o navegador
# mostra só "Failed to fetch", escondendo o problema. Assim o app recebe uma mensagem legível,
# e o erro completo continua aparecendo nos Logs do servidor.
@app.exception_handler(Exception)
async def erro_interno(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno no servidor. Tente de novo; se continuar, avise o suporte."},
        headers={"Access-Control-Allow-Origin": "*"},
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
