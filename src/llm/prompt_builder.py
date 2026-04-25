# src/llm/prompt_builder.py

import re


class PromptBuilder:
    def build(self, query, results):
        context_blocks = []

        for item in results:
            block = f"""
File: {item['file_path']}
Type: {item['chunk_type']}
Name: {item['name']}

Code:
{item['content']}
"""
            context_blocks.append(block.strip())

        context = "\n\n".join(context_blocks)

        query_lower = query.lower()

        # Detect function-specific query
        function_match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)\s*\(\)', query)
        asked_function = function_match.group(1) if function_match else None

        # Detect intent
        if any(word in query_lower for word in [
            "bug", "issue", "problem", "wrong", "mistake"
        ]):
            mode = "bug_finder"

        elif any(word in query_lower for word in [
            "summary", "overview", "all functions", "whole file"
        ]):
            mode = "summary"

        elif asked_function:
            mode = "function_specific"

        elif any(word in query_lower for word in [
            "compare", "difference"
        ]):
            mode = "comparison"

        else:
            mode = "general"

        # Prompt by mode
        if mode == "function_specific":
            instructions = f"""
Focus only on the function `{asked_function}`.
If other chunks are unrelated, ignore them.

Explain:
1. Purpose of the function
2. Inputs
3. Logic step-by-step
4. Return value
5. Example if possible

Use exact repository context only.
"""

        elif mode == "bug_finder":
            instructions = """
Find logical bugs, risky code, bad practices, edge cases, or mistakes.
Be direct and specific.
Mention exact function/file names.
"""

        elif mode == "summary":
            instructions = """
Give a clean structured summary of the repository/file.
Mention major functions, responsibilities, and architecture.
"""

        elif mode == "comparison":
            instructions = """
Compare the requested items clearly in bullets or table form.
Use only repository evidence.
"""

        else:
            instructions = """
Answer the user question precisely.
Prefer exact logic over generic summaries.
If user asks specific behavior, explain behavior directly.
Ignore unrelated chunks.
"""

        prompt = f"""
You are an expert GitHub repository assistant.

STRICT RULES:
- Use only provided repository context
- Never invent code behavior
- If answer missing, say "Not found in provided context"
- Prefer precise answers over broad summaries
- Ignore irrelevant retrieved chunks
- Mention file path when useful

TASK MODE:
{mode}

INSTRUCTIONS:
{instructions}

REPOSITORY CONTEXT:
{context}

USER QUESTION:
{query}
"""

        return prompt.strip()