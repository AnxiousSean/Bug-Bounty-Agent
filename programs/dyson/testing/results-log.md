# Dyson — live test results log

Live requests sent by user from a clean residential IP (Firefox DevTools "Edit and Resend").
Account UUID (user's own) masked as `38f4b623-…-edec`.

## 2026-11-30

### NEGATIVE — Cart IDOR @ api.dyson.com (access control enforced)
- Endpoint: `GET /apiman-gateway/dyson/cart/1.0/us/users/{userId}/carts/current`
- Test: replayed with own session, swapped `{userId}` to `00000000-0000-0000-0000-000000000000`.
- Result: **Access Denied (small JSON error, ~403)** → server verifies path-user == token-user.
- Verdict: NOT vulnerable. SAP Commerce cart service enforces per-user authz.
- Note: `{userId}` here = the ForgeRock `sub` (random UUIDv4) → not enumerable anyway.
- Residual (low priority): only a real *owned* 2nd-account id could distinguish "authz enforced"
  from "user absent", but JSON 403 strongly indicates proper enforcement. Not worth deep follow-up.

### Architecture confirmed
- Web identity = ForgeRock OpenAM (openam-dyson-euw2.id.forgerock.io = VENDOR infra, OOS to test
  directly). Dyson-side shim at api.dyson.com SSO + id.dyson.com = in scope.
- api.dyson.com apiman-gateway appears to share a per-user auth layer (cart enforced) → web API
  access-control looks solid; expect other services similar.

## Open / best remaining targets (need app capture)
- Clean-map IDOR @ appapi.cp.dyson.com (separate IoT backend, often weaker). Needs device serials
  (available from user's own registeredproducts) + app auth token.
- OAuth token bugs @ auth.cp.dyson.com (implicit/hybrid enabled, social-token grants, dyson_e2e_tests).
  Needs the app's server-issued client_id.
