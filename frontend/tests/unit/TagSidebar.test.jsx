import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import TagSidebar from "../../src/components/TagSidebar";

describe("TagSidebar", () => {
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it("mostra o carregamento e informa falha ao buscar tags", async () => {
		let finalizarBusca;
		vi.stubGlobal(
			"fetch",
			vi.fn(
				() =>
					new Promise((resolve) => {
						finalizarBusca = resolve;
					}),
			),
		);

		render(
			<TagSidebar
				tagSelecionada={null}
				aoSelecionarTag={() => {}}
				atualizacao={0}
			/>,
		);

		expect(screen.getByRole("status")).toHaveTextContent("Carregando tags...");
		finalizarBusca({ ok: false });
		expect(await screen.findByRole("alert")).toHaveTextContent(
			"Não foi possível buscar as tags.",
		);
	});
});
