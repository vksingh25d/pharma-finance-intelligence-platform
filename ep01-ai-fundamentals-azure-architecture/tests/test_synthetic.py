from pfip.data.synthetic import generate_intent_questions, generate_overrun_history, generate_projects


def test_projects_are_reproducible():
    assert generate_projects(seed=7).equals(generate_projects(seed=7))


def test_project_alpha_is_phase_two_oncology():
    alpha = generate_projects().set_index("project_name").loc["Project Alpha"]
    assert (alpha["phase"], alpha["therapeutic_area"]) == ("Phase II", "Oncology")


def test_overrun_history_has_no_missing_values_and_a_realistic_label_rate():
    history = generate_overrun_history(n_rows=2000)
    assert not history.isna().any().any()
    assert 0.15 < history["overrun"].mean() < 0.45


def test_every_intent_is_represented():
    questions = generate_intent_questions(n_per_template=3)
    assert set(questions["intent"]) == {"rd_research", "clinical", "finance", "compliance", "reporting"}
