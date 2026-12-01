import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import {
  api,
  subscribeUnauthorized,
  type AuthSession,
  type EmailLoginPayload,
  type RegisterPayload,
  type StudentLoginPayload,
  type UserProfile,
} from "../../shared/api";

export type AuthStatus = "loading" | "authenticated" | "anonymous";

export interface AuthContextValue {
  status: AuthStatus;
  user: UserProfile | null;
  login(payload: EmailLoginPayload): Promise<AuthSession>;
  loginStudent(payload: StudentLoginPayload): Promise<AuthSession>;
  register(payload: RegisterPayload): Promise<AuthSession>;
  logout(): Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

/**
 * Состояние сессии: access-токен живёт в памяти клиента, при старте приложения
 * сессия восстанавливается через `/auth/refresh` (HttpOnly-cookie). При
 * неудачном refresh клиент шлёт `unauthorized` — провайдер сбрасывает профиль.
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>("loading");
  const [user, setUser] = useState<UserProfile | null>(null);

  useEffect(() => {
    let cancelled = false;

    void api
      .me()
      .then((profile) => {
        if (!cancelled) {
          setUser(profile);
          setStatus("authenticated");
        }
      })
      .catch(() => {
        if (!cancelled) {
          setUser(null);
          setStatus("anonymous");
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(
    () =>
      subscribeUnauthorized(() => {
        setUser(null);
        setStatus("anonymous");
      }),
    [],
  );

  const login = useCallback(async (payload: EmailLoginPayload) => {
    const session = await api.login(payload);
    setUser(session.user);
    setStatus("authenticated");
    return session;
  }, []);

  const loginStudent = useCallback(async (payload: StudentLoginPayload) => {
    const session = await api.loginStudent(payload);
    setUser(session.user);
    setStatus("authenticated");
    return session;
  }, []);

  const register = useCallback(async (payload: RegisterPayload) => {
    const session = await api.register(payload);
    setUser(session.user);
    setStatus("authenticated");
    return session;
  }, []);

  const logout = useCallback(async () => {
    try {
      await api.logout();
    } finally {
      setUser(null);
      setStatus("anonymous");
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ status, user, login, loginStudent, register, logout }),
    [status, user, login, loginStudent, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) {
    throw new Error("useAuth используется вне AuthProvider");
  }
  return value;
}
