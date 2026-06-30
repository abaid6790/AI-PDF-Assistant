chat_history = []

last_question = ""


def add_message(role, content):
    global last_question

    chat_history.append({
        "role": role,
        "content": content
    })

    if role == "user":
        last_question = content


def get_history(limit=6):
    return chat_history[-limit:]


def get_last_question():
    return last_question


def clear_history():
    global last_question

    chat_history.clear()
    last_question = ""