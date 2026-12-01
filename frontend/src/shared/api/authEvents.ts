/** События авторизации: клиент сообщает приложению о протухшей сессии. */

type Listener = () => void;

const listeners = new Set<Listener>();

export function subscribeUnauthorized(listener: Listener): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

export function emitUnauthorized(): void {
  for (const listener of [...listeners]) {
    listener();
  }
}
