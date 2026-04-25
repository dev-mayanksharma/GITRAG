from collections import deque


class ConversationMemory:
    def __init__(self, max_turns=5):
        self.history = deque(maxlen=max_turns)

    def add_turn(self, query):
        self.history.append(query)

    def get_last_turn(self):
        if not self.history:
            return None
        return self.history[-1]

    def is_followup(self, query):
        query = query.lower().strip()

        dependent_words = {
            "that", "it", "this", "those",
            "same", "its", "them"
        }

        words = query.split()

        # Reference words check
        if any(word in dependent_words for word in words):
            return True

        # Short vague query check
        if len(words) <= 3:
            vague_words = {
                "why", "how", "where",
                "return", "called", "then"
            }

            if any(word in vague_words for word in words):
                return True

        return False

    def clear(self):
        self.history.clear()

    def get_history(self):
        return list(self.history)