# main2.py

from src.retriever.retrieval_pipeline import RetrievalPipeline
from src.llm.prompt_builder import PromptBuilder
from src.llm.answer import AnswerGenerator


def main():
    bot = RetrievalPipeline()
    prompt_builder = PromptBuilder()
    llm = AnswerGenerator()

    print("=== GitHub Repo AI Assistant ===")
    print("Type 'exit' to quit")
    print("Type 'clear' to reset memory")

    while True:
        query = input("\nAsk: ").strip()

        if query.lower() == "exit":
            print("Goodbye")
            break

        if query.lower() == "clear":
            bot.clear_memory()
            print("Memory cleared")
            continue

        # -----------------------------
        # STEP 1: Retrieve Chunks
        # -----------------------------
        response = bot.ask(query)

        results = response["results"]

        if not results:
            print("\nNo relevant context found.")
            continue

        # -----------------------------
        # STEP 2: Build Prompt
        # -----------------------------
        prompt = prompt_builder.build(query, results)

        # -----------------------------
        # STEP 3: Generate Final Answer
        # -----------------------------
        answer = llm.generate(prompt)

        # -----------------------------
        # STEP 4: Output
        # -----------------------------
        print("\n=== Answer ===\n")
        print(answer)

        print("\n=== Sources ===\n")

        shown = set()

        for item in results:
            key = (item["file_path"], item["name"])

            if key in shown:
                continue

            shown.add(key)

            print(f"- {item['file_path']} :: {item['name']}")


if __name__ == "__main__":
    main()