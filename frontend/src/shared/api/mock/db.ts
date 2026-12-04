import type { AgeGroup, Role, UserProfile } from "../types";

/** Внутренняя запись мока: пароль и логин есть только здесь, наружу не уходят. */
export interface MockUserRecord {
  id: string;
  role: Role;
  displayName: string;
  email: string | null;
  password: string;
  ageGroup: AgeGroup;
  /** Логин ученика (без email, ADR-005). */
  login?: string;
  isActive: boolean;
  createdAt: string;
}

export interface MockClassRecord {
  id: string;
  name: string;
  grade: number;
  inviteCode: string;
  teacherId: string;
  createdAt: string;
}

export interface MockMembership {
  classId: string;
  studentId: string;
}

export interface MockDb {
  users: MockUserRecord[];
  classes: MockClassRecord[];
  memberships: MockMembership[];
}

/** Демо-данные: учитель, родитель, ученики и класс с инвайт-кодом MAT-1A. */
export function createSeedDb(): MockDb {
  const teacher: MockUserRecord = {
    id: "u-teacher",
    role: "teacher",
    displayName: "Анна Петровна",
    email: "teacher@ruschool.dev",
    password: "teacher123",
    ageGroup: "adult",
    isActive: true,
    createdAt: "2026-08-15T09:00:00Z",
  };
  const admin: MockUserRecord = {
    id: "u-admin",
    role: "admin",
    displayName: "Администратор",
    email: "admin@ruschool.dev",
    password: "admin123",
    ageGroup: "adult",
    isActive: true,
    createdAt: "2026-08-01T08:00:00Z",
  };
  const parent: MockUserRecord = {
    id: "u-parent",
    role: "parent",
    displayName: "Ольга Ивановна",
    email: "parent@ruschool.dev",
    password: "parent123",
    ageGroup: "adult",
    isActive: true,
    createdAt: "2026-09-02T10:00:00Z",
  };
  const masha: MockUserRecord = {
    id: "u-masha",
    role: "student",
    displayName: "Маша",
    email: null,
    password: "masha123",
    ageGroup: "child",
    login: "masha",
    isActive: true,
    createdAt: "2026-09-03T10:00:00Z",
  };
  const petya: MockUserRecord = {
    id: "u-petya",
    role: "student",
    displayName: "Петя",
    email: null,
    password: "petya123",
    ageGroup: "child",
    login: "petya",
    isActive: false,
    createdAt: "2026-09-04T10:00:00Z",
  };

  return {
    users: [admin, teacher, parent, masha, petya],
    classes: [
      {
        id: "c-1a",
        name: "1 «А»",
        grade: 1,
        inviteCode: "MAT-1A",
        teacherId: teacher.id,
        createdAt: "2026-09-01T07:00:00Z",
      },
      {
        id: "c-1b",
        name: "1 «Б»",
        grade: 1,
        inviteCode: "MAT-1B",
        teacherId: teacher.id,
        createdAt: "2026-09-01T07:10:00Z",
      },
    ],
    memberships: [
      { classId: "c-1a", studentId: masha.id },
      { classId: "c-1a", studentId: petya.id },
    ],
  };
}

export function toProfile(user: MockUserRecord): UserProfile {
  return {
    id: user.id,
    role: user.role,
    displayName: user.displayName,
    email: user.email,
    ageGroup: user.ageGroup,
  };
}
