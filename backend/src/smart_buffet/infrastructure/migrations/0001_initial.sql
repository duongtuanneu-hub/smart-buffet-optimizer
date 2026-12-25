-- Restaurants, their tickets and dishes. Nothing about a diner is ever stored (D-56).
-- An allergen without a row was never asked about: it counts as unverified, not as absent.

CREATE TABLE restaurants (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL UNIQUE,
    is_sample INTEGER NOT NULL CHECK (is_sample IN (0, 1)),
    created_at TEXT NOT NULL
) STRICT;

CREATE TABLE dishes (
    restaurant_id TEXT NOT NULL REFERENCES restaurants (id) ON DELETE CASCADE,
    id TEXT NOT NULL,
    position INTEGER NOT NULL,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL,
    dish_group TEXT NOT NULL,
    classification_confirmed INTEGER NOT NULL CHECK (classification_confirmed IN (0, 1)),
    portion_g REAL CHECK (portion_g > 0),
    portion_provenance TEXT NOT NULL CHECK (portion_provenance IN ('sourced', 'assumption', 'user')),
    edible_ratio REAL NOT NULL CHECK (edible_ratio > 0 AND edible_ratio <= 1),
    max_portions INTEGER CHECK (max_portions > 0),
    PRIMARY KEY (restaurant_id, id),
    UNIQUE (restaurant_id, name_key)
) STRICT;

CREATE TABLE dish_prices (
    restaurant_id TEXT NOT NULL,
    dish_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('standard', 'precooked')),
    price_per_kg INTEGER NOT NULL CHECK (price_per_kg > 0),
    provenance TEXT NOT NULL CHECK (provenance IN ('sourced', 'assumption', 'user')),
    confidence TEXT NOT NULL CHECK (confidence IN ('low', 'medium', 'high')),
    source_label TEXT,
    source_url TEXT,
    observed_on TEXT,
    note TEXT,
    PRIMARY KEY (restaurant_id, dish_id, kind),
    FOREIGN KEY (restaurant_id, dish_id) REFERENCES dishes (restaurant_id, id) ON DELETE CASCADE,
    CHECK (provenance <> 'sourced' OR source_label IS NOT NULL)
) STRICT;

-- What is known about one allergen in one dish of one restaurant. Never who asked, or why.
CREATE TABLE dish_allergens (
    restaurant_id TEXT NOT NULL,
    dish_id TEXT NOT NULL,
    allergen TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('contains', 'not_reported', 'unanswered')),
    recorded_at TEXT NOT NULL,
    PRIMARY KEY (restaurant_id, dish_id, allergen),
    FOREIGN KEY (restaurant_id, dish_id) REFERENCES dishes (restaurant_id, id) ON DELETE CASCADE
) STRICT;

CREATE TABLE ticket_tiers (
    restaurant_id TEXT NOT NULL REFERENCES restaurants (id) ON DELETE CASCADE,
    id TEXT NOT NULL,
    position INTEGER NOT NULL,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL,
    list_price INTEGER NOT NULL CHECK (list_price > 0),
    surcharge_percent REAL NOT NULL CHECK (surcharge_percent BETWEEN 0 AND 100),
    tax_percent REAL NOT NULL CHECK (tax_percent BETWEEN 0 AND 100),
    PRIMARY KEY (restaurant_id, id),
    UNIQUE (restaurant_id, name_key)
) STRICT;

CREATE TABLE tier_dishes (
    restaurant_id TEXT NOT NULL,
    tier_id TEXT NOT NULL,
    dish_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    PRIMARY KEY (restaurant_id, tier_id, dish_id),
    FOREIGN KEY (restaurant_id, tier_id)
        REFERENCES ticket_tiers (restaurant_id, id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id, dish_id) REFERENCES dishes (restaurant_id, id) ON DELETE CASCADE
) STRICT;

CREATE INDEX tier_dishes_by_dish ON tier_dishes (restaurant_id, dish_id);
