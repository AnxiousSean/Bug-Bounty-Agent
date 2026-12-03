# Matomo — review coverage log

Target: matomo-org/matomo tag `6.0.0` (+ bundled official plugin submodules).
Cross-check branch: `6.x-dev` (6.1.0-b2). Confirm builds.matomo.org/latest.zip version before reporting.

## SQL injection — raw-SQL concatenation sweep (2026-12-03) — CLEAN
- 79 `query/fetch*(... . $var)` sites + 5 interpolated ORDER BY: all are config table names
  (`Common::prefixTable`) or int-cast (`(int)$limit`, `array_map('intval', ...)`).
- `Db::deleteAllRows($orderBy)` interpolates, but every caller passes a constant.

## Segment → SQL compiler (2026-12-03) — CLEAN
- `core/Segment/SegmentExpression.php`: values always bound (`?`); LIKE wildcards escaped.
  Only `$field` is raw, and it is replaced in `Segment::getCleanedExpression()` by the
  registered `sqlSegment`; unknown names throw. Per-segment `permission` enforced in
  `getSegmentByName()`.
- `sqlFilter` callbacks returning raw SQL (`['SQL' => ...]`):
  - `TableLogAction::getIdActionFromSegment` — actionType `(int)`, name match via bound `?`.
  - `UserCountry::getCountriesForContinent` — codes from static RegionDataProvider list only.
  - `Ecommerce\Columns\Revenue::getRevenueQuery` — matchType allow-listed, idGoal hardcoded 0/-1, value `(float)` bound.
- Dynamic `sqlSegment`s: CustomVariables (loop int), ProductCategory (code constants),
  CustomDimensions (`custom_dimension_` . (int)).
- `MATCH_IDVISIT_NOT_IN` / `IN` / `NOTIN`: internal-only operators, not reachable from the parser regex.
- Live API (`plugins/Live/Model.php`): sort order normalised to ASC/DESC, limit/offset int-cast;
  `intersectSegment` goes through the same `Segment` class.

## idSite / object authorization — plugins/*/API.php (2026-12-03) — CLEAN
Method: every public method of a plugin API class is HTTP-callable (core/API/Proxy.php
`checkIfMethodIsAvailable`); there is no central access check. Tokenizer map of 482 methods
(`tools/api_access_map.php`), 153 with no check in their own body, triaged:
- Report getters: all route through helpers that call `Piwik::checkUserHasViewAccess` before
  `Archive::build` (which itself does NOT check). Verified Referrers/VisitsSummary `getNumeric`,
  DevicesDetection/DevicePlugins `getDataTable`, `Archive::createDataTableFromArchive`.
- CustomAlerts: ownership via login equality (`Validator::checkUserHasPermissionForAlert`);
  `checkAlert` re-checks view on new idSites. Stale-access via `getValuesForAlertInPast` blocked —
  values fetched with `ApiRequest::processRequest` as the current user.
- SegmentEditor get/update/delete: owner + site view + all-sites=superuser enforced.
- MobileMessaging: `checkCredentialManagementRights`.
- TagManager: all version-scoped writes call `assertUserCanEditContainerVersion`, which requires
  publish-live capability if the version is released to live. Publish gated by capability.
- Unscoped object-id queries (`WHERE id* = ?` without idsite): tracker/archiver internals,
  login-scoped (Dashboard, tokens), or global-uniqueness checks (TagManager container id).

### Killed
- ScheduledReports unsubscribe token = unsalted hash(email.time().5 rand chars). Online-only
  guessing (~52M/sec-of-creation) = brute force (excluded); impact = unsubscribe only.

## Program exclusions that shape the hunt (from policy)
Theoretical/no working exploit; info disclosure within own authz scope; analytics pollution via
tracker; brute force/DoS; CLI; superuser posting JS; blind SSRF; code not in final releases.
Policy: one InnoCraft cloud trial max; don't trigger email-sending features on live.

## Not yet reviewed
- Controller actions (`plugins/*/Controller.php`, module=X&action=Y) — separate surface from API
- New attack surface in 6.0.0 vs 5.14.3 (released, less-reviewed)
- `core/DataAccess/LogQueryBuilder*` internals (low priority)
- Innocraft premium plugins (need license)
- Tracker — deprioritised (analytics pollution excluded)
