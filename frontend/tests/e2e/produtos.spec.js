import { expect, test } from "@playwright/test";

test("CRUD de produto persiste após recarregar a aplicação", async ({
	page,
}) => {
	const nomeInicial = `Produto E2E ${Date.now()}`;
	const nomeEditado = `${nomeInicial} editado`;

	await page.goto("/");
	await page.getByRole("button", { name: "Cadastrar novo produto" }).click();

	const formulario = page.getByRole("dialog", { name: "Cadastrar produto" });
	await formulario.getByLabel("Nome").fill(nomeInicial);
	await formulario.getByLabel("Lote").fill("E2E-001");
	await formulario.getByLabel("Data de fabricação").fill("2026-01-01");
	await formulario.getByLabel("Data de validade").fill("2027-01-01");
	await formulario.getByLabel("Preço").fill("15.5");
	await formulario.getByLabel("Estoque atual").fill("8");
	await formulario.getByRole("button", { name: "Cadastrar" }).click();

	const busca = page.getByRole("searchbox", { name: "Pesquisar produtos" });
	await busca.fill(nomeInicial);
	let linhaProduto = page.getByRole("row").filter({ hasText: nomeInicial });
	await expect(linhaProduto).toBeVisible();
	await page.reload();
	await page
		.getByRole("searchbox", { name: "Pesquisar produtos" })
		.fill(nomeInicial);
	linhaProduto = page.getByRole("row").filter({ hasText: nomeInicial });
	await expect(linhaProduto).toBeVisible();

	await linhaProduto.click();
	const detalhes = page.getByRole("dialog", { name: "Detalhes do produto" });
	await detalhes.getByRole("button", { name: "Editar" }).click();
	await detalhes.getByLabel("Nome").fill(nomeEditado);
	await detalhes.getByRole("button", { name: "Salvar" }).click();

	await busca.fill(nomeEditado);
	linhaProduto = page.getByRole("row").filter({ hasText: nomeEditado });
	await expect(linhaProduto).toBeVisible();
	await page.reload();
	await page
		.getByRole("searchbox", { name: "Pesquisar produtos" })
		.fill(nomeEditado);
	linhaProduto = page.getByRole("row").filter({ hasText: nomeEditado });
	await expect(linhaProduto).toBeVisible();

	await linhaProduto.click();
	page.once("dialog", (dialog) => dialog.accept());
	await page
		.getByRole("dialog", { name: "Detalhes do produto" })
		.getByRole("button", { name: "Excluir" })
		.click();

	await expect(
		page.getByRole("row").filter({ hasText: nomeEditado }),
	).toHaveCount(0);
	await page.reload();
	await expect(
		page.getByRole("row").filter({ hasText: nomeEditado }),
	).toHaveCount(0);
});
