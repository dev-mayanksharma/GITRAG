# src/ingestion/chunker3.py

import os
from dataclasses import dataclass, asdict
from tree_sitter_languages import get_parser


@dataclass
class Chunk:
    file_path: str
    chunk_type: str
    name: str
    start_line: int
    end_line: int
    content: str


IGNORE_DIRS = {"venv", ".git", "__pycache__", "node_modules"}


def collect_python_files(folder_path: str):
    python_files = []

    for root_dir, dirs, files in os.walk(folder_path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:
            if file.endswith(".py"):
                full_path = os.path.join(root_dir, file)
                python_files.append(full_path)

    return python_files


def get_row(point):
    """
    Supports both:
    old API -> point.row
    new API -> (row, col)
    """
    if isinstance(point, tuple):
        return point[0]
    return point.row


def parse_python_file(file_path: str, parser):
    chunks = []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()

        tree = parser.parse(bytes(code, "utf-8"))
        root = tree.root_node

    except Exception as e:
        print(f"Skipping {file_path}: {e}")
        return []

    for child in root.children:

        # IMPORTS
        if child.type in ["import_statement", "import_from_statement"]:
            chunk_text = code[child.start_byte:child.end_byte]

            chunks.append(
                Chunk(
                    file_path=file_path,
                    chunk_type="import",
                    name="import",
                    start_line=get_row(child.start_point) + 1,
                    end_line=get_row(child.end_point) + 1,
                    content=chunk_text
                )
            )

        # CLASS
        elif child.type == "class_definition":

            name_node = child.child_by_field_name("name")

            if name_node is None:
                continue

            class_name = code[name_node.start_byte:name_node.end_byte]

            chunks.append(
                Chunk(
                    file_path=file_path,
                    chunk_type="class",
                    name=class_name,
                    start_line=get_row(child.start_point) + 1,
                    end_line=get_row(child.start_point) + 1,
                    content=f"class {class_name}:"
                )
            )

            body_node = child.child_by_field_name("body")

            if body_node is None:
                continue

            for item in body_node.children:
                if item.type in [
                    "function_definition",
                    "async_function_definition"
                ]:
                    method_name_node = item.child_by_field_name("name")

                    if method_name_node is None:
                        continue

                    method_name = code[
                        method_name_node.start_byte:method_name_node.end_byte
                    ]

                    method_text = code[item.start_byte:item.end_byte]

                    chunks.append(
                        Chunk(
                            file_path=file_path,
                            chunk_type="method",
                            name=f"{class_name}.{method_name}",
                            start_line=get_row(item.start_point) + 1,
                            end_line=get_row(item.end_point) + 1,
                            content=method_text
                        )
                    )

        # TOP LEVEL FUNCTIONS
        elif child.type in [
            "function_definition",
            "async_function_definition"
        ]:
            name_node = child.child_by_field_name("name")

            if name_node is None:
                continue

            func_name = code[name_node.start_byte:name_node.end_byte]

            chunk_text = code[child.start_byte:child.end_byte]

            chunks.append(
                Chunk(
                    file_path=file_path,
                    chunk_type="function",
                    name=func_name,
                    start_line=get_row(child.start_point) + 1,
                    end_line=get_row(child.end_point) + 1,
                    content=chunk_text
                )
            )

    return [asdict(chunk) for chunk in chunks]


def generate_chunks(folder_path: str):
    parser = get_parser("python")

    files = collect_python_files(folder_path)
    all_chunks = []

    for file_path in files:
        file_chunks = parse_python_file(file_path, parser)
        all_chunks.extend(file_chunks)

    return all_chunks


if __name__ == "__main__":
    chunks = generate_chunks("./target_repo")
    print("Total Chunks:", len(chunks))