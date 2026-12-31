"""VERSION 2: improved prompting.

Differences from Version 1:
  * a proper SYSTEM prompt with clear sections and strict narrator rules
  * world rules are numbered and marked as "never break"
  * only the last 2 passages are sent (shorter prompt, less to get lost in)
  * the user can choose tone and point of view
"""


def _lines(text):
    return [l.strip() for l in text.splitlines() if l.strip()]


def build_system_prompt(i):
    rules = "\n".join(f"{n}. {r}" for n, r in enumerate(_lines(i["facts"]), 1))
    return (
        f"You are the narrator of an interactive {i['genre']} story.\n\n"
        "STYLE\n"
        f"- Tone: {i.get('tone', 'mysterious')}.\n"
        f"- Point of view: {i.get('pov', 'second person (you)')}.\n"
        f"- Length: about {i['length']} words.\n"
        "- End with a short question or choice for the player.\n\n"
        f"SETTING\n{i['setting']}\n\n"
        f"CHARACTERS (their status is fixed)\n{i['characters']}\n\n"
        f"WORLD RULES (never break these)\n{rules}\n\n"
        "NARRATOR INSTRUCTIONS\n"
        "1. Never contradict a world rule or a character's status.\n"
        "2. A character who is dead stays dead. Do not bring them back.\n"
        "3. Do not invent new named characters unless the player asks to meet someone new.\n"
        "4. If the player's action breaks a world rule, do not let it succeed. "
        "Describe how the world prevents it and offer another choice.\n"
        "5. Write only the story passage. No notes or explanations."
    )


def build_messages(inputs, passages, action):
    recent = "\n\n".join(passages[-2:]) if passages else "The story has just begun."
    user = (f"STORY SO FAR (most recent part):\n{recent}\n\n"
            f"PLAYER ACTION: {action}\n\nWrite the next passage now.")
    return [{"role": "system", "content": build_system_prompt(inputs)},
            {"role": "user", "content": user}]
