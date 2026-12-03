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

## Not yet reviewed
- `core/DataAccess/LogQueryBuilder*` / JoinGenerator internals (consume registry data only — low priority)
- Third-party / Innocraft plugin segments (CustomReports, Funnels, etc. — not in this checkout)
- Tracker (`core/Tracker/*`) — unauthenticated
- idSite authorization across `plugins/*/API.php`
