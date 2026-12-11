CREATE TABLE sprints (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id INTEGER NOT NULL
        REFERENCES projects(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    goal TEXT NOT NULL DEFAULT '',
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'planned',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (char_length(title) BETWEEN 1 AND 200),
    CHECK (end_date >= start_date),
    CHECK (status IN ('planned', 'active', 'completed'))
);

CREATE TABLE sprint_requirements (
    sprint_id INTEGER NOT NULL
        REFERENCES sprints(id) ON DELETE CASCADE,
    requirement_id INTEGER NOT NULL
        REFERENCES requirements(id) ON DELETE CASCADE,
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (sprint_id, requirement_id)
);

CREATE INDEX idx_sprints_project_id
    ON sprints(project_id);

CREATE INDEX idx_sprint_requirements_requirement_id
    ON sprint_requirements(requirement_id);