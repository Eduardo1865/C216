from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.tag import Tag
from app.repositories import tags as repository
from app.schemas.tag import TagCreate


def criar_tag(tag_data: TagCreate, db: Session) -> Tag:
    if repository.obter_por_nome(db, tag_data.nome) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma tag com este nome.",
        )
    return repository.salvar_tag(db, Tag(nome=tag_data.nome))


def listar_tags(db: Session) -> list[Tag]:
    return repository.listar_tags(db)


def obter_tag(tag_id: int, db: Session) -> Tag:
    tag = repository.obter_tag(db, tag_id)
    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag não encontrada.",
        )
    return tag


def editar_tag(tag_id: int, tag_data: TagCreate, db: Session) -> Tag:
    tag = obter_tag(tag_id, db)
    if repository.obter_por_nome(db, tag_data.nome, excluir_id=tag_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma tag com este nome.",
        )
    tag.nome = tag_data.nome
    return repository.atualizar_tag(db, tag)


def excluir_tag(tag_id: int, db: Session) -> None:
    repository.excluir_tag(db, obter_tag(tag_id, db))
