-- What an owner was verified by, and what the right to use a source rests on (D-81, D-82).
-- Rows written before this version keep an empty basis. They stay readable, and the releases built
-- from them can still be worked out again, but no new release counts them.

ALTER TABLE owner_groups ADD COLUMN basis TEXT NOT NULL DEFAULT ''
    CHECK (basis IN ('', 'legal_entity', 'tax_code', 'ownership_proof'));

ALTER TABLE rights_decisions ADD COLUMN basis TEXT NOT NULL DEFAULT ''
    CHECK (basis IN ('', 'terms', 'consent'));

CREATE TRIGGER owner_groups_need_basis BEFORE INSERT ON owner_groups
WHEN (NEW.status = 'confirmed') <> (NEW.basis <> '')
BEGIN SELECT RAISE(ABORT, 'ledger: a confirmed owner needs what it was verified by'); END;

CREATE TRIGGER rights_decisions_need_basis BEFORE INSERT ON rights_decisions
WHEN (NEW.status = 'approved') <> (NEW.basis <> '')
BEGIN SELECT RAISE(ABORT, 'ledger: an approval needs what it rests on'); END;

-- What the page itself says can only be the basis when it was read and says yes.
CREATE TRIGGER rights_decisions_terms_permit BEFORE INSERT ON rights_decisions
WHEN NEW.basis = 'terms' AND 'permits' IS NOT (
    SELECT finding FROM rights_checks WHERE source_id = NEW.source_id
    ORDER BY event_id DESC LIMIT 1
)
BEGIN SELECT RAISE(ABORT, 'ledger: the terms on record do not permit this'); END;
