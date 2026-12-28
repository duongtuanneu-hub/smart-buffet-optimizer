-- Price ledger, version 1. Rows are only ever added: every table refuses UPDATE and DELETE, and a
-- second row with a known key is refused before "OR REPLACE" could remove the first.
-- Every row belongs to an event, and only to the newest one, so the state after any earlier event
-- can always be read back.
-- WITHOUT ROWID: a hidden row number would be a second key, and replacing by it goes past the guards.

CREATE TABLE ledger_events (
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL CHECK (kind <> ''),
    actor TEXT NOT NULL CHECK (actor <> ''),
    note TEXT NOT NULL,
    recorded_at TEXT NOT NULL
) STRICT;

CREATE TABLE ingredients (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    name TEXT NOT NULL CHECK (name <> ''),
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

CREATE TABLE ingredient_specs (
    id TEXT PRIMARY KEY CHECK (id <> '' AND id <> 'UNKNOWN'),
    ingredient_id TEXT NOT NULL REFERENCES ingredients (id),
    label TEXT NOT NULL CHECK (label <> ''),
    forms TEXT NOT NULL CHECK (forms <> ''),
    size_low REAL CHECK (size_low > 0),
    size_high REAL CHECK (size_high >= size_low),
    size_unit TEXT NOT NULL CHECK (size_unit IN ('', 'con_per_kg', 'g_each')),
    species TEXT NOT NULL,
    grade TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    UNIQUE (id, ingredient_id),
    CHECK ((size_low IS NULL) = (size_high IS NULL) AND (size_low IS NULL) = (size_unit = ''))
) STRICT, WITHOUT ROWID;

CREATE TABLE restaurants (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    name TEXT NOT NULL CHECK (name <> ''),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

CREATE TABLE dishes (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    restaurant_id TEXT NOT NULL REFERENCES restaurants (id),
    name TEXT NOT NULL CHECK (name <> ''),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;
CREATE INDEX dishes_restaurant ON dishes (restaurant_id);

CREATE TABLE dish_ingredients (
    dish_id TEXT NOT NULL REFERENCES dishes (id),
    ingredient_id TEXT NOT NULL REFERENCES ingredients (id),
    state TEXT NOT NULL CHECK (state IN ('raw', 'precooked')),
    spec_id TEXT,  -- NULL is UNKNOWN: the menu does not say
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (dish_id, ingredient_id, state),
    FOREIGN KEY (spec_id, ingredient_id) REFERENCES ingredient_specs (id, ingredient_id)
) STRICT, WITHOUT ROWID;
CREATE INDEX dish_ingredients_spec ON dish_ingredients (spec_id);
CREATE INDEX dish_ingredients_ingredient ON dish_ingredients (ingredient_id);

CREATE TABLE owner_groups (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    name TEXT NOT NULL CHECK (name <> ''),
    status TEXT NOT NULL CHECK (status IN ('assumed', 'confirmed')),
    role TEXT NOT NULL CHECK (role IN ('calibration', 'verification')),
    role_basis TEXT NOT NULL CHECK (role_basis IN ('legacy_import', 'hash_before_prices', 'joined_owner')),
    evidence TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    CHECK (status = 'assumed' OR evidence <> '')
) STRICT, WITHOUT ROWID;

CREATE TABLE sources (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    name TEXT NOT NULL CHECK (name <> ''),
    host TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

CREATE TABLE source_owners (
    source_id TEXT NOT NULL REFERENCES sources (id),
    owner_group_id TEXT NOT NULL REFERENCES owner_groups (id),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (source_id, event_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE rights_checks (
    source_id TEXT NOT NULL REFERENCES sources (id),
    finding TEXT NOT NULL CHECK (finding IN ('permits', 'silent', 'not_found', 'unreadable', 'forbids')),
    robots_status TEXT NOT NULL,
    robots_detail TEXT NOT NULL,
    terms_url TEXT NOT NULL,
    terms_summary TEXT NOT NULL,
    checked_date TEXT NOT NULL CHECK (checked_date = '' OR checked_date IS date(checked_date)),
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (source_id, event_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE rights_decisions (
    source_id TEXT NOT NULL REFERENCES sources (id),
    status TEXT NOT NULL CHECK (status IN ('approved', 'restricted')),
    scope TEXT NOT NULL CHECK (scope IN ('none', 'local_use', 'public_aggregate')),
    evidence TEXT NOT NULL CHECK (evidence <> ''),
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (source_id, event_id),
    CHECK ((status = 'approved') = (scope <> 'none'))
) STRICT, WITHOUT ROWID;

CREATE TABLE price_observations (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    source_id TEXT NOT NULL REFERENCES sources (id),
    ingredient_id TEXT NOT NULL REFERENCES ingredients (id),
    spec_id TEXT,  -- NULL is UNKNOWN
    role TEXT NOT NULL CHECK (role IN ('calibration', 'verification')),
    status TEXT NOT NULL,
    product_name TEXT NOT NULL,
    form TEXT NOT NULL,
    size_low REAL CHECK (size_low > 0),
    size_high REAL CHECK (size_high >= size_low),
    size_unit TEXT NOT NULL CHECK (size_unit IN ('', 'con_per_kg', 'g_each')),
    matches_spec INTEGER NOT NULL CHECK (matches_spec IN (0, 1)),
    species TEXT NOT NULL,
    grade TEXT NOT NULL,
    area TEXT NOT NULL,
    price_quote TEXT NOT NULL,
    price REAL CHECK (price > 0),  -- a missing price is NULL, never 0
    currency TEXT NOT NULL CHECK (currency <> ''),
    quantity REAL CHECK (quantity > 0),
    unit TEXT NOT NULL,
    unit_explicit INTEGER NOT NULL CHECK (unit_explicit IN (0, 1)),
    piece_g_low REAL CHECK (piece_g_low > 0),
    piece_g_high REAL CHECK (piece_g_high >= piece_g_low),
    several_prices_unclear INTEGER NOT NULL CHECK (several_prices_unclear IN (0, 1)),
    promo INTEGER NOT NULL CHECK (promo IN (0, 1)),
    in_stock TEXT NOT NULL,
    price_type TEXT NOT NULL,
    source_url TEXT NOT NULL CHECK (source_url <> ''),
    posted_date TEXT NOT NULL  -- '' when the page does not say
        CHECK (posted_date = '' OR posted_date IS date(posted_date)),
    observed_date TEXT NOT NULL CHECK (observed_date IS date(observed_date)),
    read_method TEXT NOT NULL,
    comment TEXT NOT NULL,
    price_per_kg REAL CHECK (price_per_kg > 0),
    conversion TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    duplicate_key TEXT NOT NULL,
    page_host TEXT NOT NULL,  -- one page behind shops of both roles is a leak
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    FOREIGN KEY (spec_id, ingredient_id) REFERENCES ingredient_specs (id, ingredient_id)
) STRICT, WITHOUT ROWID;
CREATE INDEX price_observations_spec ON price_observations (spec_id, id);
CREATE INDEX price_observations_page ON price_observations (source_id, page_host, event_id);
CREATE INDEX price_observations_ingredient ON price_observations (ingredient_id);
CREATE INDEX price_observations_duplicate ON price_observations (duplicate_key);

CREATE TABLE observation_corrections (
    observation_id TEXT PRIMARY KEY REFERENCES price_observations (id),
    replacement_id TEXT UNIQUE REFERENCES price_observations (id),
    reason TEXT NOT NULL CHECK (reason <> ''),
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

CREATE TABLE observation_reviews (
    observation_id TEXT NOT NULL REFERENCES price_observations (id),
    verdict TEXT NOT NULL CHECK (verdict IN ('match', 'mismatch', 'gone')),
    reviewer TEXT NOT NULL CHECK (reviewer <> ''),
    note TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (observation_id, event_id)
) STRICT, WITHOUT ROWID;

-- Prices and evidence go in before their release, inside one transaction. Once the release row is
-- there, nothing can be added to it.
CREATE TABLE price_releases (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    kind TEXT NOT NULL CHECK (kind IN ('draft', 'simulation')),
    rule_version TEXT NOT NULL,
    rules TEXT NOT NULL,
    ledger_event INTEGER NOT NULL REFERENCES ledger_events (id),
    dataset_hash TEXT NOT NULL,
    content_hash TEXT NOT NULL UNIQUE,
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    CHECK (ledger_event < event_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE release_prices (
    release_id TEXT NOT NULL REFERENCES price_releases (id) DEFERRABLE INITIALLY DEFERRED,
    spec_id TEXT NOT NULL REFERENCES ingredient_specs (id),
    price_per_kg INTEGER CHECK (price_per_kg > 0),
    low INTEGER,
    high INTEGER,
    owner_groups INTEGER NOT NULL,
    confirmed_groups INTEGER NOT NULL,
    observations INTEGER NOT NULL,
    note TEXT NOT NULL,
    PRIMARY KEY (release_id, spec_id),
    CHECK (price_per_kg IS NOT NULL OR note <> '')
) STRICT, WITHOUT ROWID;

CREATE TABLE release_evidence (
    release_id TEXT NOT NULL,
    spec_id TEXT NOT NULL,
    observation_id TEXT NOT NULL REFERENCES price_observations (id),
    owner_group_id TEXT NOT NULL REFERENCES owner_groups (id),
    price_per_kg REAL NOT NULL CHECK (price_per_kg > 0),
    PRIMARY KEY (release_id, spec_id, observation_id),
    FOREIGN KEY (release_id, spec_id) REFERENCES release_prices (release_id, spec_id)
        DEFERRABLE INITIALLY DEFERRED
) STRICT, WITHOUT ROWID;
CREATE INDEX release_evidence_observation ON release_evidence (observation_id);

CREATE TABLE release_decisions (
    release_id TEXT NOT NULL REFERENCES price_releases (id),
    action TEXT NOT NULL CHECK (action IN ('approve', 'publish', 'revoke')),
    content_hash TEXT NOT NULL,
    note TEXT NOT NULL CHECK (note <> ''),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id),
    PRIMARY KEY (release_id, event_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE verification_locks (
    id TEXT PRIMARY KEY CHECK (id <> ''),
    release_id TEXT NOT NULL REFERENCES price_releases (id),
    content_hash TEXT NOT NULL,
    dataset_hash TEXT NOT NULL,
    metrics TEXT NOT NULL CHECK (metrics <> ''),
    locked_on TEXT NOT NULL CHECK (locked_on IS date(locked_on)),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

CREATE TABLE verification_openings (
    lock_id TEXT PRIMARY KEY REFERENCES verification_locks (id),  -- each lock opens once
    observations INTEGER NOT NULL CHECK (observations > 0),
    reason TEXT NOT NULL CHECK (reason <> ''),
    event_id INTEGER NOT NULL REFERENCES ledger_events (id)
) STRICT, WITHOUT ROWID;

-- An observation carries the role its owner has when it is recorded, never another one.
CREATE TRIGGER observation_role BEFORE INSERT ON price_observations
WHEN NEW.role IS NOT (
    SELECT g.role FROM source_owners AS o JOIN owner_groups AS g ON g.id = o.owner_group_id
    WHERE o.source_id = NEW.source_id ORDER BY o.event_id DESC LIMIT 1
)
BEGIN SELECT RAISE(ABORT, 'ledger: role of the observation is not the role of its owner'); END;

-- Outside the first import, an owner gets its role in an event before any price of its shops.
CREATE TRIGGER observation_role_first BEFORE INSERT ON price_observations
WHEN EXISTS (
    SELECT 1 FROM source_owners AS o JOIN owner_groups AS g ON g.id = o.owner_group_id
    WHERE o.source_id = NEW.source_id AND g.role_basis = 'hash_before_prices'
      AND g.event_id = NEW.event_id
)
BEGIN SELECT RAISE(ABORT, 'ledger: the role must be recorded before the prices'); END;

CREATE TRIGGER correction_goes_forward BEFORE INSERT ON observation_corrections
WHEN NEW.replacement_id = NEW.observation_id OR EXISTS (
    SELECT 1 FROM price_observations AS new, price_observations AS old
    WHERE new.id = NEW.replacement_id AND old.id = NEW.observation_id
      AND new.event_id <= old.event_id
)
BEGIN SELECT RAISE(ABORT, 'ledger: a replacement must be newer than what it replaces'); END;

CREATE TRIGGER release_prices_sealed BEFORE INSERT ON release_prices
WHEN EXISTS (SELECT 1 FROM price_releases WHERE id = NEW.release_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the release is sealed'); END;

CREATE TRIGGER release_evidence_sealed BEFORE INSERT ON release_evidence
WHEN EXISTS (SELECT 1 FROM price_releases WHERE id = NEW.release_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the release is sealed'); END;

CREATE TRIGGER release_decision_content BEFORE INSERT ON release_decisions
WHEN NEW.content_hash IS NOT (SELECT content_hash FROM price_releases WHERE id = NEW.release_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the decision is about other content'); END;

CREATE TRIGGER release_publish_needs_approval BEFORE INSERT ON release_decisions
WHEN NEW.action = 'publish' AND (
    (SELECT kind FROM price_releases WHERE id = NEW.release_id) <> 'draft'
    OR 'approve' IS NOT (
        SELECT action FROM release_decisions WHERE release_id = NEW.release_id
        ORDER BY event_id DESC LIMIT 1
    )
)
BEGIN SELECT RAISE(ABORT, 'ledger: publishing needs an approved draft'); END;

-- The same guards for every table.

CREATE TRIGGER ledger_events_no_update BEFORE UPDATE ON ledger_events
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ledger_events_no_delete BEFORE DELETE ON ledger_events
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ledger_events_no_replace BEFORE INSERT ON ledger_events
WHEN EXISTS (SELECT 1 FROM ledger_events WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER ingredients_no_update BEFORE UPDATE ON ingredients
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ingredients_no_delete BEFORE DELETE ON ingredients
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ingredients_no_replace BEFORE INSERT ON ingredients
WHEN EXISTS (SELECT 1 FROM ingredients WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER ingredients_newest_event BEFORE INSERT ON ingredients
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER ingredient_specs_no_update BEFORE UPDATE ON ingredient_specs
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ingredient_specs_no_delete BEFORE DELETE ON ingredient_specs
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER ingredient_specs_no_replace BEFORE INSERT ON ingredient_specs
WHEN EXISTS (SELECT 1 FROM ingredient_specs WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER ingredient_specs_newest_event BEFORE INSERT ON ingredient_specs
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER restaurants_no_update BEFORE UPDATE ON restaurants
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER restaurants_no_delete BEFORE DELETE ON restaurants
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER restaurants_no_replace BEFORE INSERT ON restaurants
WHEN EXISTS (SELECT 1 FROM restaurants WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER restaurants_newest_event BEFORE INSERT ON restaurants
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER dishes_no_update BEFORE UPDATE ON dishes
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER dishes_no_delete BEFORE DELETE ON dishes
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER dishes_no_replace BEFORE INSERT ON dishes
WHEN EXISTS (SELECT 1 FROM dishes WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER dishes_newest_event BEFORE INSERT ON dishes
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER dish_ingredients_no_update BEFORE UPDATE ON dish_ingredients
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER dish_ingredients_no_delete BEFORE DELETE ON dish_ingredients
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER dish_ingredients_no_replace BEFORE INSERT ON dish_ingredients
WHEN EXISTS (SELECT 1 FROM dish_ingredients WHERE dish_id = NEW.dish_id AND ingredient_id = NEW.ingredient_id AND state = NEW.state)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER dish_ingredients_newest_event BEFORE INSERT ON dish_ingredients
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER owner_groups_no_update BEFORE UPDATE ON owner_groups
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER owner_groups_no_delete BEFORE DELETE ON owner_groups
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER owner_groups_no_replace BEFORE INSERT ON owner_groups
WHEN EXISTS (SELECT 1 FROM owner_groups WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER owner_groups_newest_event BEFORE INSERT ON owner_groups
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER sources_no_update BEFORE UPDATE ON sources
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER sources_no_delete BEFORE DELETE ON sources
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER sources_no_replace BEFORE INSERT ON sources
WHEN EXISTS (SELECT 1 FROM sources WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER sources_newest_event BEFORE INSERT ON sources
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER source_owners_no_update BEFORE UPDATE ON source_owners
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER source_owners_no_delete BEFORE DELETE ON source_owners
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER source_owners_no_replace BEFORE INSERT ON source_owners
WHEN EXISTS (SELECT 1 FROM source_owners WHERE source_id = NEW.source_id AND event_id = NEW.event_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER source_owners_newest_event BEFORE INSERT ON source_owners
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER rights_checks_no_update BEFORE UPDATE ON rights_checks
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER rights_checks_no_delete BEFORE DELETE ON rights_checks
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER rights_checks_no_replace BEFORE INSERT ON rights_checks
WHEN EXISTS (SELECT 1 FROM rights_checks WHERE source_id = NEW.source_id AND event_id = NEW.event_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER rights_checks_newest_event BEFORE INSERT ON rights_checks
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER rights_decisions_no_update BEFORE UPDATE ON rights_decisions
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER rights_decisions_no_delete BEFORE DELETE ON rights_decisions
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER rights_decisions_no_replace BEFORE INSERT ON rights_decisions
WHEN EXISTS (SELECT 1 FROM rights_decisions WHERE source_id = NEW.source_id AND event_id = NEW.event_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER rights_decisions_newest_event BEFORE INSERT ON rights_decisions
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER price_observations_no_update BEFORE UPDATE ON price_observations
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER price_observations_no_delete BEFORE DELETE ON price_observations
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER price_observations_no_replace BEFORE INSERT ON price_observations
WHEN EXISTS (SELECT 1 FROM price_observations WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER price_observations_newest_event BEFORE INSERT ON price_observations
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER observation_corrections_no_update BEFORE UPDATE ON observation_corrections
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER observation_corrections_no_delete BEFORE DELETE ON observation_corrections
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER observation_corrections_no_replace BEFORE INSERT ON observation_corrections
WHEN EXISTS (SELECT 1 FROM observation_corrections WHERE (observation_id = NEW.observation_id) OR replacement_id = NEW.replacement_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER observation_corrections_newest_event BEFORE INSERT ON observation_corrections
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER observation_reviews_no_update BEFORE UPDATE ON observation_reviews
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER observation_reviews_no_delete BEFORE DELETE ON observation_reviews
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER observation_reviews_no_replace BEFORE INSERT ON observation_reviews
WHEN EXISTS (SELECT 1 FROM observation_reviews WHERE observation_id = NEW.observation_id AND event_id = NEW.event_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER observation_reviews_newest_event BEFORE INSERT ON observation_reviews
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER price_releases_no_update BEFORE UPDATE ON price_releases
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER price_releases_no_delete BEFORE DELETE ON price_releases
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER price_releases_no_replace BEFORE INSERT ON price_releases
WHEN EXISTS (SELECT 1 FROM price_releases WHERE (id = NEW.id) OR content_hash = NEW.content_hash)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER price_releases_newest_event BEFORE INSERT ON price_releases
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER release_prices_no_update BEFORE UPDATE ON release_prices
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_prices_no_delete BEFORE DELETE ON release_prices
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_prices_no_replace BEFORE INSERT ON release_prices
WHEN EXISTS (SELECT 1 FROM release_prices WHERE release_id = NEW.release_id AND spec_id = NEW.spec_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER release_evidence_no_update BEFORE UPDATE ON release_evidence
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_evidence_no_delete BEFORE DELETE ON release_evidence
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_evidence_no_replace BEFORE INSERT ON release_evidence
WHEN EXISTS (SELECT 1 FROM release_evidence WHERE release_id = NEW.release_id AND spec_id = NEW.spec_id AND observation_id = NEW.observation_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER release_decisions_no_update BEFORE UPDATE ON release_decisions
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_decisions_no_delete BEFORE DELETE ON release_decisions
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER release_decisions_no_replace BEFORE INSERT ON release_decisions
WHEN EXISTS (SELECT 1 FROM release_decisions WHERE release_id = NEW.release_id AND event_id = NEW.event_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER release_decisions_newest_event BEFORE INSERT ON release_decisions
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER verification_locks_no_update BEFORE UPDATE ON verification_locks
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER verification_locks_no_delete BEFORE DELETE ON verification_locks
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER verification_locks_no_replace BEFORE INSERT ON verification_locks
WHEN EXISTS (SELECT 1 FROM verification_locks WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER verification_locks_newest_event BEFORE INSERT ON verification_locks
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

CREATE TRIGGER verification_openings_no_update BEFORE UPDATE ON verification_openings
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER verification_openings_no_delete BEFORE DELETE ON verification_openings
BEGIN SELECT RAISE(ABORT, 'ledger: rows are only added'); END;

CREATE TRIGGER verification_openings_no_replace BEFORE INSERT ON verification_openings
WHEN EXISTS (SELECT 1 FROM verification_openings WHERE lock_id = NEW.lock_id)
BEGIN SELECT RAISE(ABORT, 'ledger: the row exists already'); END;

CREATE TRIGGER verification_openings_newest_event BEFORE INSERT ON verification_openings
WHEN NEW.event_id IS NOT (SELECT max(id) FROM ledger_events)
BEGIN SELECT RAISE(ABORT, 'ledger: rows belong to the newest event'); END;

-- "The split was made before this ledger" can only be said before the ledger holds any price.
CREATE TRIGGER owner_groups_legacy_first BEFORE INSERT ON owner_groups
WHEN NEW.role_basis = 'legacy_import' AND EXISTS (SELECT 1 FROM price_observations)
BEGIN SELECT RAISE(ABORT, 'ledger: a legacy role is only for the first import'); END;
