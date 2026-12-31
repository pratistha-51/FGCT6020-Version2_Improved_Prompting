from prompts import build_messages

INPUTS = {"genre": "Fantasy", "characters": "Mira (DEAD)", "setting": "A harbour",
          "facts": "Iron cannot cross water.\nThe bell rings at dawn.", "length": 200,
          "tone": "dark", "pov": "third person"}


def test_system_prompt_has_numbered_rules_and_dead_rule():
    system = build_messages(INPUTS, [], "I run.")[0]
    assert system["role"] == "system"
    assert "1. Iron cannot cross water." in system["content"]
    assert "2. The bell rings at dawn." in system["content"]
    assert "stays dead" in system["content"]
    assert "Tone: dark" in system["content"]


def test_only_last_two_passages_are_sent():
    msgs = build_messages(INPUTS, ["one", "two", "three"], "I run.")
    user = msgs[1]["content"]
    assert "two" in user and "three" in user and "one" not in user
    assert "I run." in user
