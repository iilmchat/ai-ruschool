import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, api, type AdminUser } from "../../shared/api";
import { UsersTab } from "./UsersTab";

vi.mock("../auth/AuthProvider", () => ({
  useAuth: () => ({
    user: {
      id: "u-admin",
      role: "admin",
      displayName: "Администратор",
      email: "admin@ruschool.dev",
      ageGroup: "adult",
    },
  }),
}));

const admin: AdminUser = {
  id: "u-admin",
  role: "admin",
  displayName: "Администратор",
  email: "admin@ruschool.dev",
  login: null,
  isActive: true,
  createdAt: "2026-08-01T08:00:00Z",
};

const masha: AdminUser = {
  id: "u-masha",
  role: "student",
  displayName: "Маша",
  email: null,
  login: "masha",
  isActive: true,
  createdAt: "2026-09-03T10:00:00Z",
};

function mockUsers() {
  return vi.spyOn(api, "listAdminUsers").mockResolvedValue({
    items: [admin, masha],
    total: 2,
    limit: 100,
    offset: 0,
  });
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("UsersTab", () => {
  it("показывает self-protection и не даёт менять собственную запись", async () => {
    mockUsers();
    render(<UsersTab onChanged={vi.fn()} />);

    expect(await screen.findByText("Маша")).toBeDefined();
    expect(
      screen.getByText("Свою учётную запись менять нельзя (self_protection)."),
    ).toBeDefined();
    expect(screen.getByLabelText("Роль: Администратор")).toHaveProperty("disabled", true);
    expect(screen.getAllByRole("button", { name: "Сменить роль" })[0]).toHaveProperty(
      "disabled",
      true,
    );
    expect(screen.getAllByRole("button", { name: "Отключить" })).toHaveLength(2);
  });

  it("передаёт поиск и фильтр по роли в API", async () => {
    const list = mockUsers();
    render(<UsersTab onChanged={vi.fn()} />);
    await screen.findByText("Маша");

    fireEvent.change(screen.getByLabelText("Поиск"), {
      target: { value: "Маша" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Найти" }));
    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith({ q: "Маша", limit: 100, role: undefined }),
    );

    fireEvent.change(screen.getByLabelText("Роль"), { target: { value: "teacher" } });
    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith({
        q: "Маша",
        limit: 100,
        role: "teacher",
      }),
    );
  });

  it("меняет роль только после подтверждения", async () => {
    mockUsers();
    const update = vi.spyOn(api, "updateAdminUser").mockResolvedValue({
      ...masha,
      role: "teacher",
    });
    render(<UsersTab onChanged={vi.fn()} />);
    await screen.findByText("Маша");
    const row = within(screen.getByText("Маша").closest("tr") as HTMLElement);

    fireEvent.change(screen.getByLabelText("Роль: Маша"), {
      target: { value: "teacher" },
    });
    fireEvent.click(row.getByRole("button", { name: "Сменить роль" }));

    expect(screen.getByRole("dialog", { name: "Сменить роль?" })).toBeDefined();
    expect(update).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Подтвердить" }));

    await waitFor(() =>
      expect(update).toHaveBeenCalledWith("u-masha", { role: "teacher" }),
    );
  });

  it("показывает ошибку 403 self_protection", async () => {
    mockUsers();
    vi.spyOn(api, "updateAdminUser").mockRejectedValue(
      new ApiError(403, "self_protection", "Нельзя изменить себя"),
    );
    render(<UsersTab onChanged={vi.fn()} />);
    await screen.findByText("Маша");
    const row = within(screen.getByText("Маша").closest("tr") as HTMLElement);

    fireEvent.click(row.getByRole("button", { name: "Отключить" }));
    fireEvent.click(screen.getByRole("button", { name: "Подтвердить" }));

    expect(
      await screen.findByText("Нельзя изменить собственную учётную запись."),
    ).toBeDefined();
  });
});
