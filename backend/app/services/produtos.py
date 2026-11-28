import re
import unicodedata
from datetime import date, datetime
from io import BytesIO
from math import isfinite
from zipfile import BadZipFile

from fastapi import HTTPException, UploadFile, status
from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel
from openpyxl.utils.exceptions import InvalidFileException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.models.produto import Produto
from app.models.tag import Tag
from app.repositories import produtos as repository
from app.schemas.produto import ProdutoCreate

MAX_PLANILHA_BYTES = 10 * 1024 * 1024
MAX_LINHAS_PLANILHA = 10_000


def normalizar_cabecalho(valor: object) -> str:
    texto = unicodedata.normalize("NFKD", str(valor or ""))
    return texto.encode("ascii", "ignore").decode("ascii").strip().casefold()


def valor_obrigatorio(valor: object, campo: str, linha: int) -> str:
    texto = str(valor or "").strip()
    if not texto:
        raise ValueError(f"Linha {linha}: o campo {campo} é obrigatório.")
    return texto


def converter_data(valor: object, campo: str, linha: int) -> date:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        try:
            convertido = from_excel(valor)
            if isinstance(convertido, datetime):
                return convertido.date()
            if isinstance(convertido, date):
                return convertido
        except (OverflowError, ValueError):
            pass
    if isinstance(valor, str):
        texto = valor.strip()
        try:
            return date.fromisoformat(texto)
        except ValueError:
            pass
        try:
            dia, mes, ano = (int(parte) for parte in texto.split("/"))
            return date(ano, mes, dia)
        except ValueError:
            pass
    raise ValueError(f"Linha {linha}: data inválida no campo {campo}.")


def converter_tags(valor: object, linha: int) -> list[str]:
    if valor is None or not str(valor).strip():
        return []
    tags = list(
        dict.fromkeys(
            tag.strip() for tag in re.split(r"[;,]", str(valor)) if tag.strip()
        )
    )
    if any(len(tag) > 100 for tag in tags):
        raise ValueError(f"Linha {linha}: cada tag pode ter no máximo 100 caracteres.")
    return tags


def obter_tags(tag_ids: list[int], db: Session) -> list[Tag]:
    ids = list(dict.fromkeys(tag_ids))
    if not ids:
        return []

    tags = repository.obter_tags_por_ids(db, ids)
    encontrados = {tag.id for tag in tags}
    ausentes = [tag_id for tag_id in ids if tag_id not in encontrados]
    if ausentes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tags não encontradas: {ausentes}",
        )
    return tags


def criar_produto(produto_data: ProdutoCreate, db: Session) -> Produto:
    produto = Produto(
        nome=produto_data.nome,
        lote=produto_data.lote,
        dataFabricacao=produto_data.dataFabricacao,
        dataValidade=produto_data.dataValidade,
        preco=produto_data.preco,
        estoqueAtual=produto_data.estoqueAtual,
        foto=produto_data.foto,
        tags=obter_tags(produto_data.tag_ids, db),
    )
    return repository.salvar_produto(db, produto)


async def importar_produtos(
    planilha: UploadFile,
    db: Session,
) -> dict[str, int]:
    try:
        if not (planilha.filename or "").lower().endswith(".xlsx"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Envie uma planilha no formato .xlsx.",
            )
        conteudo = await planilha.read(MAX_PLANILHA_BYTES + 1)
    finally:
        await planilha.close()

    if len(conteudo) > MAX_PLANILHA_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="A planilha deve ter no máximo 10 MB.",
        )
    if not conteudo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A planilha está vazia.",
        )

    try:
        workbook = load_workbook(BytesIO(conteudo), read_only=True, data_only=True)
    except (BadZipFile, InvalidFileException, OSError, ValueError, EOFError) as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não foi possível ler a planilha .xlsx enviada.",
        ) from error

    try:
        if not workbook.worksheets:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="A planilha não contém abas.",
            )

        worksheet = workbook.worksheets[0]
        cabecalhos = next(
            worksheet.iter_rows(min_row=1, max_row=1, values_only=True),
            None,
        )
        if not cabecalhos:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="A primeira aba não contém cabeçalhos.",
            )

        colunas = {
            normalizar_cabecalho(cabecalho): indice
            for indice, cabecalho in enumerate(cabecalhos)
            if cabecalho is not None
        }
        colunas_obrigatorias = {
            "nome": "Nome",
            "lote": "Lote",
            "data de fabricacao": "Data de fabricação",
            "data de validade": "Data de validade",
            "preco": "Preço",
            "estoque atual": "Estoque atual",
        }
        ausentes = [
            rotulo
            for chave, rotulo in colunas_obrigatorias.items()
            if chave not in colunas
        ]
        if ausentes:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Cabeçalhos obrigatórios ausentes: {', '.join(ausentes)}.",
            )

        registros: list[tuple[ProdutoCreate, list[str]]] = []
        for numero_linha, valores in enumerate(
            worksheet.iter_rows(min_row=2, values_only=True),
            start=2,
        ):
            if numero_linha > MAX_LINHAS_PLANILHA + 1:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="A planilha pode conter no máximo 10.000 linhas.",
                )
            if not any(valor is not None and str(valor).strip() for valor in valores):
                continue

            valores_por_campo = {
                campo: valores[indice] if indice < len(valores) else None
                for campo, indice in colunas.items()
            }
            if normalizar_cabecalho(valores_por_campo.get("nome")) in {
                "total",
                "total geral",
            } and all(
                valores_por_campo.get(campo) is None
                or not str(valores_por_campo.get(campo)).strip()
                for campo in (
                    "lote",
                    "data de fabricacao",
                    "data de validade",
                    "preco",
                    "estoque atual",
                    "tags",
                )
            ):
                continue

            try:
                nome = valor_obrigatorio(
                    valores_por_campo.get("nome"),
                    "Nome",
                    numero_linha,
                )
                lote = valor_obrigatorio(
                    valores_por_campo.get("lote"),
                    "Lote",
                    numero_linha,
                )
                if len(nome) > 150 or len(lote) > 150:
                    raise ValueError(
                        f"Linha {numero_linha}: nome e lote podem ter no máximo 150 caracteres."
                    )

                produto_data = ProdutoCreate.model_validate(
                    {
                        "nome": nome,
                        "lote": lote,
                        "dataFabricacao": converter_data(
                            valores_por_campo.get("data de fabricacao"),
                            "Data de fabricação",
                            numero_linha,
                        ),
                        "dataValidade": converter_data(
                            valores_por_campo.get("data de validade"),
                            "Data de validade",
                            numero_linha,
                        ),
                        "preco": valores_por_campo.get("preco"),
                        "estoqueAtual": valores_por_campo.get("estoque atual"),
                        "foto": None,
                    }
                )
                if not isfinite(produto_data.preco) or produto_data.preco < 0:
                    raise ValueError(
                        f"Linha {numero_linha}: o preço deve ser um número não negativo."
                    )
                if produto_data.estoqueAtual < 0:
                    raise ValueError(
                        f"Linha {numero_linha}: o estoque deve ser não negativo."
                    )

                registros.append(
                    (
                        produto_data,
                        converter_tags(
                            valores_por_campo.get("tags"),
                            numero_linha,
                        ),
                    )
                )
            except ValidationError as error:
                campo = error.errors()[0]["loc"][0]
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=f"Linha {numero_linha}: valor inválido no campo {campo}.",
                ) from error
            except ValueError as error:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=str(error),
                ) from error
    finally:
        workbook.close()

    if not registros:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="A planilha não contém produtos para importar.",
        )

    nomes_tags = {nome for _, tags in registros for nome in tags}
    tags_por_nome = {
        tag.nome: tag for tag in repository.obter_tags_por_nomes(db, nomes_tags)
    }
    novas_tags = [Tag(nome=nome) for nome in nomes_tags if nome not in tags_por_nome]
    repository.adicionar_tags(db, novas_tags)
    tags_por_nome.update({tag.nome: tag for tag in novas_tags})

    produtos_novos = [
        Produto(
            nome=produto_data.nome,
            lote=produto_data.lote,
            dataFabricacao=produto_data.dataFabricacao,
            dataValidade=produto_data.dataValidade,
            preco=produto_data.preco,
            estoqueAtual=produto_data.estoqueAtual,
            foto=None,
            tags=[tags_por_nome[nome] for nome in nomes],
        )
        for produto_data, nomes in registros
    ]
    repository.salvar_produtos(db, produtos_novos)
    return {"quantidade": len(produtos_novos)}


def listar_produtos(db: Session) -> list[Produto]:
    return repository.listar_produtos(db)


def buscar_produtos_por_tag(tag_id: int, db: Session) -> list[Produto]:
    if repository.obter_tag(db, tag_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag não encontrada.",
        )
    return repository.listar_por_tag(db, tag_id)


def editar_produto(
    produto_id: int,
    produto_data: ProdutoCreate,
    db: Session,
) -> Produto:
    produto = repository.obter_produto(db, produto_id)
    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )

    produto.tags = obter_tags(produto_data.tag_ids, db)
    produto.nome = produto_data.nome
    produto.lote = produto_data.lote
    produto.dataFabricacao = produto_data.dataFabricacao
    produto.dataValidade = produto_data.dataValidade
    produto.preco = produto_data.preco
    produto.estoqueAtual = produto_data.estoqueAtual
    produto.foto = produto_data.foto
    return repository.atualizar_produto(db, produto)


def excluir_produto(produto_id: int, db: Session) -> None:
    produto = repository.obter_produto(db, produto_id)
    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )
    repository.excluir_produto(db, produto)
