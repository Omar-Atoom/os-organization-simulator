// * Safe Same-Origin API helper preventing "Unexpected token '<'" HTML parse crashes

export function resolveApiBase(): string {
  // * Unified Next.js App Router: frontend + /api/* live on the same origin
  return "";
}

export async function parseJsonSafe<T>(res: Response): Promise<T | null> {
  try {
    const contentType = res.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
      return null;
    }
    return (await res.json()) as T;
  } catch {
    return null;
  }
}
