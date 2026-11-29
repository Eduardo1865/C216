import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import ProdutoForm from "../../src/components/ProdutoForm";

describe("ProdutoForm", () => {
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it("envia os campos do produto e fecha após o cadastro", async () => {
		const aoCadastrar = vi.fn();
		const aoFechar = vi.fn();
		const fetch = vi
			.fn()
			.mockResolvedValueOnce({ ok: true, json: async () => [] })
			.mockResolvedValueOnce({
				ok: true,
				json: async () => ({ id: 1 }),
			});
		vi.stubGlobal("fetch", fetch);

		render(<ProdutoForm aoCadastrar={aoCadastrar} aoFechar={aoFechar} />);
		fireEvent.change(screen.getByLabelText("Nome"), {
			target: { value: "Cafe especial" },
		});
		fireEvent.change(screen.getByLabelText("Lote"), {
			target: { value: "L-2026" },
		});
		fireEvent.change(screen.getByLabelText("Data de fabricação"), {
			target: { value: "2026-01-01" },
		});
		fireEvent.change(screen.getByLabelText("Data de validade"), {
			target: { value: "2027-01-01" },
		});
		fireEvent.change(screen.getByLabelText("Preço"), {
			target: { value: "15.5" },
		});
		fireEvent.change(screen.getByLabelText("Estoque atual"), {
			target: { value: "8" },
		});
		fireEvent.click(screen.getByRole("button", { name: "Cadastrar" }));

		await waitFor(() => {
			expect(aoCadastrar).toHaveBeenCalledOnce();
			expect(aoFechar).toHaveBeenCalledOnce();
		});
		expect(JSON.parse(fetch.mock.calls[1][1].body)).toMatchObject({
			nome: "Cafe especial",
			lote: "L-2026",
			preco: 15.5,
			estoqueAtual: 8,
		});
	});

	it("mostra erro quando a API rejeita o cadastro", async () => {
		vi.stubGlobal(
			"fetch",
			vi
				.fn()
				.mockResolvedValueOnce({ ok: true, json: async () => [] })
				.mockResolvedValueOnce({ ok: false }),
		);

		render(<ProdutoForm aoCadastrar={() => {}} aoFechar={() => {}} />);
		fireEvent.change(screen.getByLabelText("Nome"), {
			target: { value: "Cafe" },
		});
		fireEvent.change(screen.getByLabelText("Lote"), {
			target: { value: "L-1" },
		});
		fireEvent.change(screen.getByLabelText("Data de fabricação"), {
			target: { value: "2026-01-01" },
		});
		fireEvent.change(screen.getByLabelText("Data de validade"), {
			target: { value: "2027-01-01" },
		});
		fireEvent.change(screen.getByLabelText("Preço"), {
			target: { value: "1" },
		});
		fireEvent.change(screen.getByLabelText("Estoque atual"), {
			target: { value: "1" },
		});
		fireEvent.click(screen.getByRole("button", { name: "Cadastrar" }));

		expect(
			await screen.findByText("Não foi possível cadastrar o produto."),
		).toBeInTheDocument();
	});
});
