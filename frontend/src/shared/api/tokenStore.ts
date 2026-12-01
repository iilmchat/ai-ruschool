/** Хранилище access-токена: только память вкладки (refresh — HttpOnly-cookie). */
export interface AccessTokenStore {
  get(): string | null;
  set(token: string | null): void;
}

export function createTokenStore(): AccessTokenStore {
  let token: string | null = null;
  return {
    get: () => token,
    set: (value) => {
      token = value;
    },
  };
}
