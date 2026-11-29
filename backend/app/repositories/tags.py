from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tag import Tag


def obter_tag(db: Session, tag_id: int) -> Tag | None:
    return db.get(Tag, tag_id)


def obter_por_nome(db: Session, nome: str, excluir_id: int | None = None) -> Tag | None:
    query = select(Tag).where(Tag.nome == nome)
    if excluir_id is not None:
        query = query.where(Tag.id != excluir_id)
    return db.scalar(query)


def listar_tags(db: Session) -> list[Tag]:
    return list(db.scalars(select(Tag).order_by(Tag.id)).all())


def salvar_tag(db: Session, tag: Tag) -> Tag:
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def atualizar_tag(db: Session, tag: Tag) -> Tag:
    db.commit()
    db.refresh(tag)
    return tag


def excluir_tag(db: Session, tag: Tag) -> None:
    db.delete(tag)
    db.commit()
