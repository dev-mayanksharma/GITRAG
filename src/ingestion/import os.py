import os
from dataclasses import dataclass, asdict
from tree_sitter_languages import get_parser, get_language


@dataclass
class CodeChunk:
    content: str
    metadata: dict

    def to_dict(self):
        return asdict(self)


class UniversalCodeChunker:
    def __init__(self):
        self.extension_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".java": "java",
            ".cpp": "cpp",
            ".c": "c",
            ".go": "go",
            ".rs": "rust",
            ".php": "php",
            ".rb": "ruby",
        }

        self.query_map = {
            "python": """
                (function_definition) @f
                (class_definition) @c
            """,

            "javascript": """
                (function_declaration) @f
                (class_declaration) @c
                (method_definition) @f
            """,

            "typescript": """
                (function_declaration) @f
                (class_declaration) @c
                (method_definition) @f
            """,

            "java": """
                (method_declaration) @f
                (class_declaration) @c
            """,

            "cpp": """
                (function_definition) @f
                (class_specifier) @c
            """,

            "c": """
                (function_definition) @f
            """,

            "go": """
                (function_declaration) @f
                (method_declaration) @f
                (type_declaration) @c
            """,

            "rust": """
                (function_item) @f
                (struct_item) @c
                (impl_item) @c
            """,

            "php": """
                (function_definition) @f
                (class_declaration) @c
            """,

            "ruby": """
                (method) @f
                (class) @c
            """
        }

    def get_chunks(self, file_path: str, code_content: str):
        ext = os.path.splitext(file_path)[1].lower()
        lang_name = self.extension_map.get(ext)

        if not lang_name:
            return []

        try:
            parser = get_parser(lang_name)
            language = get_language(lang_name)

            tree = parser.parse(bytes(code_content, "utf8"))

            query_string = self.query_map.get(lang_name, "")
            query = language.query(query_string)

            captures = query.captures(tree.root_node)

            chunks = []

            for node, tag in captures:
                start_byte = node.start_byte
                end_byte = node.end_byte

                chunk_text = code_content[start_byte:end_byte]

                chunk = CodeChunk(
                    content=chunk_text,
                    metadata={
                        "file": file_path,
                        "language": lang_name,
                        "type": "function" if tag == "f" else "class",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    }
                )

                chunks.append(chunk.to_dict())

            return chunks

        except Exception as e:
            print(f"Error parsing {file_path}: {e}")
            return []


# ---------------- TEST ----------------

if __name__ == "__main__":
    sample_code = """
def login(user):
    return True

class User:
    def get_name(self):
        return "Mayank"
"""

    chunker = UniversalCodeChunker()
    result = chunker.get_chunks("test.py", sample_code)

    for i, chunk in enumerate(result, start=1):
        print(f"\n----- CHUNK {i} -----")
        print(chunk["content"])
        print(chunk["metadata"])