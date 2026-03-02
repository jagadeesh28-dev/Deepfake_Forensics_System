CREATE TRIGGER IF NOT EXISTS prevent_reassignment
BEFORE UPDATE OF assigned_reviewer_id ON cases
WHEN OLD.assigned_reviewer_id IS NOT NULL AND NEW.assigned_reviewer_id != OLD.assigned_reviewer_id
BEGIN
    SELECT RAISE(ABORT, 'Reviewer reassignment forbidden');
END;

CREATE TRIGGER IF NOT EXISTS prevent_reopen
BEFORE UPDATE OF status ON cases
WHEN OLD.status = 'CLOSED' AND NEW.status != 'CLOSED'
BEGIN
    SELECT RAISE(ABORT, 'Cannot reopen CLOSED case');
END;
