CREATE TABLE test_runs (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sprint_id INTEGER NOT NULL REFERENCES sprints(id) ON DELETE CASCADE,
    test_case_id INTEGER NOT NULL REFERENCES test_cases(id) ON DELETE CASCADE,
    test_case_title VARCHAR(200) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'in_progress'
        CHECK (status IN ('in_progress', 'passed', 'failed')),
    executed_by VARCHAR(200) NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    CHECK (completed_at IS NULL OR completed_at >= started_at)
);

CREATE TABLE test_step_results (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    test_run_id INTEGER NOT NULL REFERENCES test_runs(id) ON DELETE CASCADE,
    test_step_id INTEGER REFERENCES test_steps(id) ON DELETE SET NULL,
    position INTEGER NOT NULL CHECK (position > 0),
    instruction TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'not_run'
        CHECK (status IN ('not_run', 'passed', 'failed')),
    actual_result TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    executed_at TIMESTAMPTZ,
    UNIQUE (test_run_id, position)
);

CREATE INDEX idx_test_runs_sprint_id
    ON test_runs(sprint_id);

CREATE INDEX idx_test_runs_test_case_id
    ON test_runs(test_case_id);

CREATE INDEX idx_test_runs_status
    ON test_runs(status);

CREATE INDEX idx_test_step_results_test_run_id
    ON test_step_results(test_run_id);

CREATE INDEX idx_test_step_results_test_step_id
    ON test_step_results(test_step_id);