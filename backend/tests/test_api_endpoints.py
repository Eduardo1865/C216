def dados_produto(nome: str) -> dict[str, object]:
    return {
        "nome": nome,
        "lote": "E2E-001",
        "dataFabricacao": "2026-01-01",
        "dataValidade": "2027-01-01",
        "preco": 15.5,
        "estoqueAtual": 8,
        "tag_ids": [],
    }


def test_endpoints_executam_crud_de_produtos(client):
    criado = client.post("/produtos/", json=dados_produto("Cafe especial"))

    assert criado.status_code == 201
    produto_id = criado.json()["id"]
    assert criado.json()["nome"] == "Cafe especial"

    listagem = client.get("/produtos/")
    assert listagem.status_code == 200
    assert [produto["id"] for produto in listagem.json()] == [produto_id]

    atualizado = client.put(
        f"/produtos/{produto_id}",
        json=dados_produto("Cafe torrado"),
    )
    assert atualizado.status_code == 200
    assert atualizado.json()["nome"] == "Cafe torrado"

    excluido = client.delete(f"/produtos/{produto_id}")
    assert excluido.status_code == 204
    assert client.get("/produtos/").json() == []
    assert (
        client.put(
            f"/produtos/{produto_id}",
            json=dados_produto("Cafe"),
        ).status_code
        == 404
    )


def test_endpoints_de_tags_validam_duplicidade_e_exclusao(client):
    criada = client.post("/tags/", json={"nome": "Mercearia"})

    assert criada.status_code == 201
    tag_id = criada.json()["id"]
    assert client.get("/tags/").json()[0]["nome"] == "Mercearia"
    assert client.post("/tags/", json={"nome": "Mercearia"}).status_code == 409

    atualizada = client.put(f"/tags/{tag_id}", json={"nome": "Alimentos"})
    assert atualizada.status_code == 200
    assert atualizada.json()["nome"] == "Alimentos"

    assert client.delete(f"/tags/{tag_id}").status_code == 204
    assert client.get(f"/tags/{tag_id}").status_code == 404
