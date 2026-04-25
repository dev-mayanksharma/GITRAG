from sentence_transformers import SentenceTransformer
import torch

MODEL_NAME = "BAAI/bge-small-en-v1.5"

_model = None


def get_model():
    global _model

    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading model on {device}")

        _model = SentenceTransformer(MODEL_NAME, device=device)

    return _model


if __name__ == "__main__":
    model = get_model()
    print("Model Ready")
    print(model.get_sentence_embedding_dimension())