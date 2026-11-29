from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagResponse
from app.services import tags as service

router = APIRouter(prefix="/tags", tags=["Tags"])


@router.post(
    "/",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_tag(tag_data: TagCreate, db: Session = Depends(get_db)) -> Tag:
    return service.criar_tag(tag_data, db)


@router.get("/", response_model=list[TagResponse])
def listar_tags(db: Session = Depends(get_db)) -> list[Tag]:
    return service.listar_tags(db)


@router.get("/{tag_id}", response_model=TagResponse)
def obter_tag(tag_id: int, db: Session = Depends(get_db)) -> Tag:
    return service.obter_tag(tag_id, db)


@router.put("/{tag_id}", response_model=TagResponse)
def editar_tag(
    tag_id: int,
    tag_data: TagCreate,
    db: Session = Depends(get_db),
) -> Tag:
    return service.editar_tag(tag_id, tag_data, db)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_tag(tag_id: int, db: Session = Depends(get_db)) -> None:
    service.excluir_tag(tag_id, db)
