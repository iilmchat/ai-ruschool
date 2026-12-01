import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// vitest globals выключены — очищаем DOM явно после каждого теста.
afterEach(() => {
  cleanup();
});
