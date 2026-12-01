/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Режим API: `mock` (по умолчанию) или `real` (SPEC § 2). */
  readonly VITE_API_MODE?: string;
  /** База API в режиме real; по умолчанию `/api/v1` (прокси Vite). */
  readonly VITE_API_BASE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
