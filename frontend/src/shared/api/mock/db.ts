import type { AgeGroup, ClassSummary, Role, UserProfile } from "../types";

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
  };
  const parent: MockUserRecord = {
    id: "u-parent",
    role: "parent",
    displayName: "Ольга Ивановна",
    email: "parent@ruschool.dev",
    password: "parent123",
    ageGroup: "adult",
  };
  const masha: MockUserRecord = {
    id: "u-masha",
    role: "student",
    displayName: "Маша",
    email: null,
    password: "masha123",
    ageGroup: "child",
    login: "masha",
  };
  const petya: MockUserRecord = {
    id: "u-petya",
    role: "student",
    displayName: "Петя",
    email: null,
    password: "petya123",
    ageGroup: "child",
    login: "petya",
  };

  return {
    users: [teacher, parent, masha, petya],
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

export function toClassSummary(db: MockDb, cls: MockClassRecord): ClassSummary {
  return {
    id: cls.id,
    name: cls.name,
    grade: cls.grade,
    inviteCode: cls.inviteCode,
    teacherId: cls.teacherId,
    memberCount: db.memberships.filter((m) => m.classId === cls.id).length,
    createdAt: cls.createdAt,
  };
}
