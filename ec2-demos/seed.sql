-- Synthetic patient records for the database demo. Everything here is randomly generated;
-- no real people. Re-running this file drops and recreates the tables.

SELECT setseed(0.42);

DROP TABLE IF EXISTS encounters;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS diagnoses;

CREATE TABLE diagnoses (
    code text PRIMARY KEY,
    description text NOT NULL
);

INSERT INTO diagnoses (code, description) VALUES
    ('E11.9', 'Type 2 diabetes without complications'),
    ('I10', 'Essential hypertension'),
    ('J06.9', 'Acute upper respiratory infection'),
    ('J45.909', 'Asthma, uncomplicated'),
    ('K21.9', 'Gastro-esophageal reflux disease'),
    ('M54.5', 'Low back pain'),
    ('N39.0', 'Urinary tract infection'),
    ('R07.9', 'Chest pain, unspecified'),
    ('S93.401A', 'Ankle sprain, initial encounter'),
    ('F41.1', 'Generalized anxiety disorder');

CREATE TABLE patients (
    patient_id integer PRIMARY KEY,
    mrn text UNIQUE NOT NULL,
    first_name text NOT NULL,
    last_name text NOT NULL,
    birth_date date NOT NULL,
    sex text NOT NULL,
    zip text NOT NULL
);

INSERT INTO patients
SELECT
    i,
    'MRN' || lpad(i::text, 7, '0'),
    (ARRAY['Ana', 'Ben', 'Chloe', 'Dev', 'Elena', 'Femi', 'Grace', 'Hiro', 'Imani', 'Jonah',
           'Kai', 'Lena', 'Marco', 'Nia', 'Omar', 'Priya'])[1 + floor(random() * 16)::int],
    (ARRAY['Garcia', 'Nguyen', 'Smith', 'Okafor', 'Kowalski', 'Patel', 'Johnson', 'Kim',
           'Rossi', 'Haddad', 'Brown', 'Novak'])[1 + floor(random() * 12)::int],
    date '1940-01-01' + floor(random() * 30000)::int,
    (ARRAY['F', 'M'])[1 + floor(random() * 2)::int],
    (ARRAY['60601', '60607', '60614', '60622', '60637', '60640', '60647', '60657'])
        [1 + floor(random() * 8)::int]
FROM generate_series(1, 50000) AS i;

CREATE TABLE encounters (
    encounter_id integer PRIMARY KEY,
    patient_id integer NOT NULL REFERENCES patients,
    encounter_date date NOT NULL,
    department text NOT NULL,
    diagnosis_code text NOT NULL REFERENCES diagnoses,
    length_of_stay_days integer NOT NULL,
    charges numeric(10, 2) NOT NULL
);

WITH codes AS (SELECT array_agg(code ORDER BY code) AS all_codes FROM diagnoses)
INSERT INTO encounters
SELECT
    i,
    1 + floor(random() * 50000)::int,
    date '2024-01-01' + floor(sqrt(random()) * 730)::int,
    (ARRAY['Emergency', 'Primary Care', 'Cardiology', 'Orthopedics', 'Pulmonology'])
        [1 + floor(random() * 5)::int],
    all_codes[1 + floor(random() * cardinality(all_codes))::int],
    floor(random() * random() * 10)::int,
    round((100 + random() * random() * 20000)::numeric, 2)
FROM generate_series(1, 500000) AS i
CROSS JOIN codes;

CREATE INDEX ON encounters (patient_id);
CREATE INDEX ON encounters (encounter_date);
