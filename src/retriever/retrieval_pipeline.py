from src.retriever.search import Retriever
from src.retriever.memory import ConversationMemory


class RetrievalPipeline:
    def __init__(self):
        self.retriever = Retriever()
        self.memory = ConversationMemory()

    def ask(self, query):
        original_query = query

        if self.memory.is_followup(query):
            last_query = self.memory.get_last_turn()

            if last_query:
                query = query + " related to " + last_query

        results = self.retriever.search(query)

        self.memory.add_turn(original_query)

        return {
            "query": original_query,
            "search_query": query,
            "results": results
        }

    def clear_memory(self):
        self.memory.clear()