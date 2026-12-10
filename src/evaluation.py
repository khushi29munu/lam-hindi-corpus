import random
from src.normalizer import comparison_key


def create_eval_set(documents, eval_size=200, seed=42):
    valid_documents = [
        document for document in documents
        if comparison_key(document.get("text", ""))
    ]

    if len(valid_documents) <= eval_size:
        raise ValueError("Not enough documents to create a separate evaluation set.")

    shuffled = list(valid_documents)
    random.Random(seed).shuffle(shuffled)

    return shuffled[eval_size:], shuffled[:eval_size]


def check_contamination(training_documents, evaluation_documents):
    training_keys = {
        comparison_key(document.get("text", ""))
        for document in training_documents
    }

    contaminated = []

    for document in evaluation_documents:
        key = comparison_key(document.get("text", ""))
        if key and key in training_keys:
            contaminated.append(document)

    return contaminated


def check_cross_script_contamination(
    training_documents,
    evaluation_documents,
    threshold=0.85
):
    from difflib import SequenceMatcher
    from indic_transliteration import sanscript

    def compare_groups(hindi_documents, hinglish_documents):
        matches = []

        hinglish_keys = [
            (doc, comparison_key(doc["text"]))
            for doc in hinglish_documents
        ]

        for hindi_doc in hindi_documents:
            converted = sanscript.transliterate(
                hindi_doc["text"],
                sanscript.DEVANAGARI,
                sanscript.ITRANS
            )
            hindi_key = comparison_key(converted)

            if not hindi_key:
                continue

            for hinglish_doc, hinglish_key in hinglish_keys:
                if not hinglish_key:
                    continue

                max_length = max(len(hindi_key), len(hinglish_key))
                min_length = min(len(hindi_key), len(hinglish_key))

                if min_length / max_length < threshold:
                    continue

                similarity = SequenceMatcher(
                    None, hindi_key, hinglish_key, autojunk=True
                ).ratio()

                if similarity >= threshold:
                    matches.append({
                        "hindi_document": hindi_doc,
                        "hinglish_document": hinglish_doc,
                        "similarity": round(similarity, 4),
                        "review_required": True
                    })

        return matches

    training_hindi = [
        doc for doc in training_documents
        if doc.get("language") == "hi"
    ]
    training_hinglish = [
        doc for doc in training_documents
        if doc.get("language") == "hi-Latn"
    ]
    evaluation_hindi = [
        doc for doc in evaluation_documents
        if doc.get("language") == "hi"
    ]
    evaluation_hinglish = [
        doc for doc in evaluation_documents
        if doc.get("language") == "hi-Latn"
    ]

    return (
        compare_groups(training_hindi, evaluation_hinglish)
        + compare_groups(evaluation_hindi, training_hinglish)
    )
