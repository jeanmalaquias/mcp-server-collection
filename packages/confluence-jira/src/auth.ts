/** Bearer-token auth for the HTTP transport. stdio inherits host trust. */

/**
 * Validate an HTTP Authorization header against the expected bearer token.
 * Returns true only for `Authorization: Bearer <expected>` with a non-empty
 * expected token.
 */
export function isAuthorized(
  authorizationHeader: string | undefined,
  expectedToken: string | undefined,
): boolean {
  if (!expectedToken) {
    return false;
  }
  if (!authorizationHeader) {
    return false;
  }
  const prefix = "Bearer ";
  if (!authorizationHeader.startsWith(prefix)) {
    return false;
  }
  return authorizationHeader.slice(prefix.length) === expectedToken;
}
