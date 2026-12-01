import type { Role } from "../../shared/api";
import type { TranslationKey } from "../../shared/i18n";

/** Подписи ролей для чипа пользователя и навигации. */
export const ROLE_LABEL_KEYS: Record<Role, TranslationKey> = {
  student: "role.student",
  teacher: "role.teacher",
  parent: "role.parent",
  admin: "role.admin",
};
