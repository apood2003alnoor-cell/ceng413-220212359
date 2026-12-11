CREATE TABLE projects (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL CHECK (char_length(btrim(title)) BETWEEN 1 AND 200),
    description text NOT NULL DEFAULT '' CHECK (char_length(description) <= 5000),
    archived boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE epics (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id integer NOT NULL REFERENCES projects (id),
    title text NOT NULL CHECK (char_length(btrim(title)) BETWEEN 1 AND 200),
    description text NOT NULL DEFAULT '' CHECK (char_length(description) <= 5000),
    priority text NOT NULL DEFAULT 'medium' CHECK (priority IN ('high', 'medium', 'low')),
    archived boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX epics_project_id_idx ON epics (project_id);

CREATE TABLE requirements (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    epic_id integer NOT NULL REFERENCES epics (id),
    title text NOT NULL CHECK (char_length(btrim(title)) BETWEEN 1 AND 200),
    acceptance_criteria text NOT NULL DEFAULT '' CHECK (char_length(acceptance_criteria) <= 5000),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX requirements_epic_id_idx ON requirements (epic_id);

CREATE TABLE test_cases (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    requirement_id integer NOT NULL REFERENCES requirements (id),
    title text NOT NULL CHECK (char_length(btrim(title)) BETWEEN 1 AND 200),
    copied_from_id integer REFERENCES test_cases (id) ON DELETE SET NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX test_cases_requirement_id_idx ON test_cases (requirement_id);

CREATE TABLE test_steps (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    test_case_id integer NOT NULL REFERENCES test_cases (id) ON DELETE CASCADE,
    position integer NOT NULL CHECK (position > 0),
    instruction text NOT NULL CHECK (char_length(btrim(instruction)) BETWEEN 1 AND 2000),
    UNIQUE (test_case_id, position)
);

CREATE INDEX test_steps_test_case_id_idx ON test_steps (test_case_id);
