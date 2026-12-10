"""Rotas do módulo de carros. Na API principal basta:  app.include_router(router)"""
from fastapi import APIRouter

from .rotas_carros import router as router_carros
from .rotas_custos_fixos import router as router_custos_fixos
from .rotas_manutencao import router as router_manutencao
from .rotas_media import router as router_media

router = APIRouter()
router.include_router(router_carros)
router.include_router(router_manutencao)
router.include_router(router_custos_fixos)
router.include_router(router_media)
