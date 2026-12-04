import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, type AdminAuditEntry } from "../../shared/api";
import { AuditTab } from "./AuditTab";

const entry: AdminAuditEntry = {
  id: "aud-1",
  actorId: "u-admin",
  action: "admin.provider.created",
  target: "p-openai",
  at: "2026-12-04T09:00:00Z",
  meta: { providerId: "p-openai", kind: "openai" },
};

afterEach(() => {
  vi.restoreAllMocks();
});

describe("AuditTab", () => {
  it("фильтрует по точному action и actorId", async () => {
    const list = vi.spyOn(api, "listAdminAudit").mockResolvedValue({
      items: [entry],
      total: 1,
      limit: 20,
      offset: 0,
    });
    render(<AuditTab />);
    expect(await screen.findByText("admin.provider.created")).toBeDefined();

    fireEvent.change(screen.getByLabelText("Действие"), {
      target: { value: "admin.provider.created" },
    });
    fireEvent.change(screen.getByLabelText("Actor ID"), {
      target: { value: "u-admin" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Применить" }));

    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith({
        action: "admin.provider.created",
        actorId: "u-admin",
        limit: 20,
        offset: 0,
      }),
    );
  });

  it("листает страницы и показывает диапазон", async () => {
    const list = vi.spyOn(api, "listAdminAudit").mockImplementation(async (params) => {
      const offset = params?.offset ?? 0;
      return offset === 0
        ? { items: [entry], total: 25, limit: 20, offset: 0 }
        : { items: [{ ...entry, id: "aud-21" }], total: 25, limit: 20, offset: 20 };
    });
    render(<AuditTab />);
    expect(await screen.findByText("Показано 1–1 из 25")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Далее" }));
    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith({
        action: undefined,
        actorId: undefined,
        limit: 20,
        offset: 20,
      }),
    );
    expect(await screen.findByText("Показано 21–21 из 25")).toBeDefined();
  });

  it("скрывает потенциальные секреты в meta", async () => {
    vi.spyOn(api, "listAdminAudit").mockResolvedValue({
      items: [{ ...entry, meta: { providerId: "p-openai", apiKey: "sk-secret-1234" } }],
      total: 1,
      limit: 20,
      offset: 0,
    });
    const { container } = render(<AuditTab />);
    await screen.findByText("admin.provider.created");
    expect(container.textContent).not.toContain("sk-secret-1234");
    expect(container.textContent).toContain("providerId");
  });
});
