from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.produto import Produto
from app.models.tag import Tag


def obter_produto(db: Session, produto_id: int) -> Produto | None:
    return db.get(Produto, produto_id)


def listar_produtos(db: Session) -> list[Produto]:
    return list(db.scalars(select(Produto).order_by(Produto.id)).all())


def listar_por_tag(db: Session, tag_id: int) -> list[Produto]:
    query = (
        select(Produto).join(Produto.tags).where(Tag.id == tag_id).order_by(Produto.id)
    )
    return list(db.scalars(query).unique().all())


def obter_tag(db: Session, tag_id: int) -> Tag | None:
    return db.get(Tag, tag_id)


def obter_tags_por_ids(db: Session, tag_ids: list[int]) -> list[Tag]:
    if not tag_ids:
        return []
    return list(db.scalars(select(Tag).where(Tag.id.in_(tag_ids))).all())


def obter_tags_por_nomes(db: Session, nomes: set[str]) -> list[Tag]:
    if not nomes:
        return []
    return list(db.scalars(select(Tag).where(Tag.nome.in_(nomes))).all())


def adicionar_tags(db: Session, tags: list[Tag]) -> None:
    db.add_all(tags)
    db.flush()


def salvar_produto(db: Session, produto: Produto) -> Produto:
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto


def salvar_produtos(db: Session, produtos: list[Produto]) -> None:
    db.add_all(produtos)
    db.commit()


def atualizar_produto(db: Session, produto: Produto) -> Produto:
    db.commit()
    db.refresh(produto)
    return produto


def excluir_produto(db: Session, produto: Produto) -> None:
    db.delete(produto)
    db.commit()
