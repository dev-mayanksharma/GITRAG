import json
def load_chunks(file_path):
    with open(file_path,"r",encoding="utf-8") as f:
        chunks = json.load(f)
        
    return chunks 


if __name__ == "__main__":
    data = load_chunks("data/chunks.json")
    print("Total chunks:", len(data))
    print(data[0])
        