from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.produto import Produto
from app.schemas.produto import ProdutoCreate, ProdutoResponse
from app.services import produtos as service

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.post(
    "/",
    response_model=ProdutoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_produto(
    produto_data: ProdutoCreate,
    db: Session = Depends(get_db),
) -> Produto:
    return service.criar_produto(produto_data, db)


@router.post(
    "/importar",
    status_code=status.HTTP_201_CREATED,
)
async def importar_produtos(
    planilha: Annotated[UploadFile, File()],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, int]:
    return await service.importar_produtos(planilha, db)


@router.get(
    "/",
    response_model=list[ProdutoResponse],
)
def listar_produtos(
    db: Session = Depends(get_db),
) -> list[Produto]:
    return service.listar_produtos(db)


@router.get(
    "/por-tag/{tag_id}",
    response_model=list[ProdutoResponse],
)
def buscar_produtos_por_tag(
    tag_id: int,
    db: Session = Depends(get_db),
) -> list[Produto]:
    return service.buscar_produtos_por_tag(tag_id, db)


@router.put(
    "/{produto_id}",
    response_model=ProdutoResponse,
)
def editar_produto(
    produto_id: int,
    produto_data: ProdutoCreate,
    db: Session = Depends(get_db),
) -> Produto:
    return service.editar_produto(produto_id, produto_data, db)


@router.delete(
    "/{produto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_produto(
    produto_id: int,
    db: Session = Depends(get_db),
) -> None:
    service.excluir_produto(produto_id, db)
