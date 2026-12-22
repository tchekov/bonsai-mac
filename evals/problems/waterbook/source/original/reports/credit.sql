-- Prepaid water. The requests in credit.tsv are played through one by one in the
-- order of "seq"; triggers turn them into entries of the journal.
CREATE TABLE request (
    seq       INTEGER,
    kind      TEXT,
    person_id INTEGER,
    other_id  INTEGER,
    amount    INTEGER,
    ref       INTEGER
);

CREATE TABLE account (
    person_id INTEGER UNIQUE,
    balance   INTEGER NOT NULL DEFAULT 0,
    refused   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE journal (
    entry     INTEGER PRIMARY KEY,
    seq       INTEGER,
    kind      TEXT,
    person_id INTEGER,
    other_id  INTEGER,
    amount    INTEGER,
    balance   INTEGER,              -- of the account, after the entry
    code      INTEGER,              -- check number, chained to the entry before
    voided    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX journal_seq ON journal (seq);

-- An account opens with its first request. It can't go below zero: such a request
-- is only counted.
CREATE TRIGGER journal_check BEFORE INSERT ON journal
BEGIN
    INSERT INTO account (person_id)
    SELECT NEW.person_id
    WHERE NOT EXISTS (SELECT 1 FROM account WHERE person_id = NEW.person_id);

    UPDATE account SET refused = refused + 1
    WHERE person_id = NEW.person_id AND balance + NEW.amount < 0;

    SELECT RAISE(IGNORE)
    FROM account
    WHERE person_id = NEW.person_id AND balance + NEW.amount < 0;
END;

-- An accepted entry changes the balance and gets its check number. Water moved to
-- somebody else then appears a second time, on the other account.
CREATE TRIGGER journal_post AFTER INSERT ON journal
BEGIN
    UPDATE account SET balance = balance + NEW.amount
    WHERE person_id = NEW.person_id;

    UPDATE journal
    SET balance = (SELECT balance FROM account WHERE person_id = NEW.person_id),
        code = (COALESCE((SELECT code FROM journal WHERE code IS NOT NULL
                          ORDER BY entry DESC LIMIT 1), 7) * 36599634
                + NEW.amount) % 999999937
    WHERE entry = NEW.entry;

    INSERT INTO journal (seq, kind, person_id, amount)
    SELECT NEW.seq, 'move', NEW.other_id, -NEW.amount
    WHERE NEW.kind = 'move';

    UPDATE account SET balance = balance - NEW.amount
    WHERE NEW.kind = 'move' AND person_id = NEW.other_id;
END;

CREATE TRIGGER request_grant AFTER INSERT ON request WHEN NEW.kind IN ('grant', 'draw')
BEGIN
    INSERT INTO journal (seq, kind, person_id, amount)
    VALUES (NEW.seq, NEW.kind, NEW.person_id,
            CASE NEW.kind WHEN 'draw' THEN -NEW.amount ELSE NEW.amount END);
END;

CREATE TRIGGER request_move AFTER INSERT ON request
WHEN NEW.kind = 'move' AND NEW.other_id <> NEW.person_id
BEGIN
    INSERT INTO journal (seq, kind, person_id, other_id, amount)
    VALUES (NEW.seq, 'move', NEW.person_id, NEW.other_id, -NEW.amount);
END;

-- A void takes back what request "ref" did: its first entry, then the second one of
-- a move. Asking twice does no harm, an entry is only voided once.
CREATE TRIGGER request_void AFTER INSERT ON request WHEN NEW.kind = 'void'
BEGIN
    UPDATE journal SET voided = 1
    WHERE entry = (SELECT MIN(entry) FROM journal WHERE seq = NEW.ref AND kind <> 'void');

    UPDATE journal SET voided = 1
    WHERE entry = (SELECT MIN(entry) + 1 FROM journal WHERE seq = NEW.ref AND kind = 'move');
END;

CREATE TRIGGER journal_void AFTER UPDATE OF voided ON journal
BEGIN
    INSERT INTO journal (seq, kind, person_id, amount)
    VALUES (NEW.seq, 'void', NEW.person_id, -NEW.amount);
END;

INSERT INTO request
SELECT CAST(seq AS INTEGER), kind, CAST(person_id AS INTEGER),
       CAST(NULLIF(other_id, '') AS INTEGER), CAST(amount AS INTEGER),
       CAST(NULLIF(ref, '') AS INTEGER)
FROM in_credit
ORDER BY CAST(seq AS INTEGER);

SELECT 'person|balance|refused';

SELECT person_id, balance, refused
FROM account
ORDER BY person_id;

SELECT 'entry|seq|kind|person|amount|balance|code|void';

SELECT entry, seq, kind, person_id, amount, balance, code,
       CASE voided WHEN 1 THEN 'x' ELSE '' END
FROM journal
ORDER BY entry;
