chat_history = []

current_topic = ""


def add_message(role, content):
    chat_history.append({
        "role": role,
        "content": content
    })


def get_history(limit=6):
    return chat_history[-limit:]


def clear_history():
    global current_topic

    chat_history.clear()
    current_topic = ""


def set_topic(topic):
    global current_topic

    current_topic = topic


def get_topic():
    return current_topic