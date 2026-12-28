/** Frontend runtime configuration sourced from Vite environment variables. */
export const env = {
  apiBaseUrl: (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/+$/, ""),
  apiV1Prefix: (import.meta.env.VITE_API_V1_PREFIX ?? "/api/v1").replace(
    /\/+$/,
    "",
  ),
} as const;

export function buildApiUrl(path: string): string {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${env.apiBaseUrl}${env.apiV1Prefix}${normalizedPath}`;
}
