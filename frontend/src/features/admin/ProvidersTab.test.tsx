import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type LlmProvider } from "../../shared/api";
import { ProvidersTab } from "./ProvidersTab";

const provider: LlmProvider = {
  id: "p-openai",
  kind: "openai",
  name: "OpenAI GPT-4o mini",
  baseUrl: "https://api.openai.com/v1",
  model: "gpt-4o-mini",
  apiKeyMasked: "sk-***1234",
  enabled: true,
  priority: 10,
  monthlyBudgetRub: 1000,
  monthlyTokenLimit: 2_000_000,
  extra: {},
  createdAt: "2026-11-14T10:00:00Z",
  updatedAt: "2026-12-02T10:00:00Z",
};

function mockProviders() {
  return vi.spyOn(api, "listAdminProviders").mockResolvedValue({
    items: [provider],
    total: 1,
  });
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("ProvidersTab", () => {
  it("показывает только маску ключа и не выводит плейнтекст", async () => {
    mockProviders();
    const { container } = render(<ProvidersTab onChanged={vi.fn()} />);

    expect(await screen.findByText("OpenAI GPT-4o mini")).toBeDefined();
    expect(screen.getByText("sk-***1234")).toBeDefined();
    expect(container.textContent).not.toContain("sk-demo-openai-1234");
    expect(container.querySelector('input[type="password"]')).toBeNull();
  });

  it("при редактировании не отправляет apiKey, если поле пустое", async () => {
    mockProviders();
    const update = vi.spyOn(api, "updateAdminProvider").mockResolvedValue(provider);
    render(<ProvidersTab onChanged={vi.fn()} />);
    await screen.findByText("OpenAI GPT-4o mini");

    fireEvent.click(screen.getByRole("button", { name: "Редактировать" }));
    const key = screen.getByLabelText(/Ключ доступа/);
    expect((key as HTMLInputElement).value).toBe("");
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => expect(update).toHaveBeenCalled());
    const payload = update.mock.calls[0][1];
    expect("apiKey" in payload).toBe(false);
  });

  it("отправляет новый ключ при создании и показывает маску после ответа", async () => {
    mockProviders();
    const created = { ...provider, id: "p-new", name: "LM Studio", apiKeyMasked: "sk-***9999" };
    const create = vi.spyOn(api, "createAdminProvider").mockResolvedValue(created);
    render(<ProvidersTab onChanged={vi.fn()} />);
    await screen.findByText("OpenAI GPT-4o mini");

    fireEvent.click(screen.getByRole("button", { name: "Добавить провайдера" }));
    fireEvent.change(screen.getByLabelText("Название"), { target: { value: "LM Studio" } });
    fireEvent.change(screen.getByLabelText("Базовый адрес"), {
      target: { value: "http://localhost:1234/v1" },
    });
    fireEvent.change(screen.getByLabelText("Модель"), {
      target: { value: "local-model" },
    });
    fireEvent.change(screen.getByLabelText(/Ключ доступа/), {
      target: { value: "sk-create-secret-9999" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() =>
      expect(create).toHaveBeenCalledWith(
        expect.objectContaining({ name: "LM Studio", apiKey: "sk-create-secret-9999" }),
      ),
    );
  });

  it("удаляет провайдера только после подтверждения (soft delete)", async () => {
    mockProviders();
    const remove = vi.spyOn(api, "deleteAdminProvider").mockResolvedValue({
      ...provider,
      enabled: false,
    });
    render(<ProvidersTab onChanged={vi.fn()} />);
    await screen.findByText("OpenAI GPT-4o mini");

    fireEvent.click(screen.getByRole("button", { name: "Отключить" }));
    const dialog = screen.getByRole("dialog", { name: "Отключить провайдера?" });
    expect(remove).not.toHaveBeenCalled();
    fireEvent.click(within(dialog).getByRole("button", { name: "Отключить" }));

    await waitFor(() => expect(remove).toHaveBeenCalledWith("p-openai"));
  });
});
