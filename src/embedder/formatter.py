def format_chunk(chunk):
    return f"""
File: {chunk['file_path']}
Type: {chunk['chunk_type']}
Name: {chunk['name']}

{chunk['content']}
""".strip()