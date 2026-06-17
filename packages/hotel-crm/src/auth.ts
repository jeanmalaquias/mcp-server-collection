/** Bearer-token auth for the HTTP transport. stdio inherits host trust. */

/** Validate `Authorization: Bearer <expected>`; false unless it matches exactly. */
export function isAuthorized(
  authorizationHeader: string | undefined,
  expectedToken: string | undefined,
): boolean {
  if (!expectedToken || !authorizationHeader) {
    return false;
  }
  const prefix = "Bearer ";
  if (!authorizationHeader.startsWith(prefix)) {
    return false;
  }
  return authorizationHeader.slice(prefix.length) === expectedToken;
}
