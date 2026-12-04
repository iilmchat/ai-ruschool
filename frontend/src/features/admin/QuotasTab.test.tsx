import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type QuotaList } from "../../shared/api";
import { QuotasTab } from "./QuotasTab";

const quotas: QuotaList = {
  periodStart: "2026-12-01T00:00:00Z",
  total: 2,
  items: [
    {
      providerId: "p-openai",
      providerName: "OpenAI GPT-4o mini",
      tokensIn: 120_000,
      tokensOut: 45_000,
      tokensTotal: 165_000,
      costRub: 850,
      calls: 320,
      budgetLimitRub: 1000,
      budgetRemainingRub: 150,
      tokenLimit: 2_000_000,
      tokensRemaining: 1_835_000,
      overBudget: false,
    },
    {
      providerId: "p-yandex",
      providerName: "YandexGPT Pro",
      tokensIn: 90_000,
      tokensOut: 30_000,
      tokensTotal: 120_000,
      costRub: 420,
      calls: 140,
      budgetLimitRub: 3000,
      budgetRemainingRub: 2580,
      tokenLimit: 100_000,
      tokensRemaining: 0,
      overBudget: true,
    },
  ],
};

afterEach(() => {
  vi.restoreAllMocks();
});

describe("QuotasTab", () => {
  it("показывает бары, предупреждение >80 % и превышение квоты", async () => {
    const list = vi.spyOn(api, "listAdminQuotas").mockResolvedValue(quotas);
    render(<QuotasTab onChanged={vi.fn()} />);

    expect(await screen.findByText("OpenAI GPT-4o mini")).toBeDefined();
    const budgetBar = screen.getByRole("progressbar", {
      name: "Использование бюджета: OpenAI GPT-4o mini",
    });
    expect(budgetBar.getAttribute("aria-valuenow")).toBe("85");
    expect(screen.getAllByText("Израсходовано больше 80 %").length).toBeGreaterThan(0);
    expect(screen.getByText("Квота превышена")).toBeDefined();
    expect(list).toHaveBeenCalledTimes(1);
  });

  it("переопределяет лимиты через PUT", async () => {
    vi.spyOn(api, "listAdminQuotas").mockResolvedValue(quotas);
    const update = vi.spyOn(api, "updateAdminQuota").mockResolvedValue({
      ...quotas.items[0],
      budgetLimitRub: 2000,
      tokenLimit: 3_000_000,
    });
    render(<QuotasTab onChanged={vi.fn()} />);
    await screen.findByText("OpenAI GPT-4o mini");

    fireEvent.click(screen.getAllByRole("button", { name: "Изменить лимиты" })[0]);
    fireEvent.change(screen.getByLabelText("Лимит бюджета, ₽/мес"), {
      target: { value: "2000" },
    });
    fireEvent.change(screen.getByLabelText("Лимит токенов/мес"), {
      target: { value: "3000000" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() =>
      expect(update).toHaveBeenCalledWith("p-openai", {
        monthlyBudgetRub: 2000,
        monthlyTokenLimit: 3_000_000,
      }),
    );
  });
});
