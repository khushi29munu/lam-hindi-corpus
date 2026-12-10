import hashlib

from src.normalizer import comparison_key


def exact_deduplicate(documents):
    seen_hashes = {}
    unique_documents = []
    duplicates = []

    for document in documents:
        normalized = comparison_key(document.get("text", ""))

        if not normalized:
            duplicates.append({
                **document,
                "rejection_reason": "empty_after_normalization",
                "duplicate_of": None
            })
            continue

        fingerprint = hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()

        if fingerprint in seen_hashes:
            duplicates.append({
                **document,
                "rejection_reason": "exact_duplicate",
                "duplicate_of": seen_hashes[fingerprint]
            })
        else:
            seen_hashes[fingerprint] = document["document_id"]
            unique_documents.append(document)

    return unique_documents, duplicates


def near_duplicate_pairs(
    documents,
    threshold=0.70,
    num_perm=128,
    shingle_size=2
):
    from datasketch import MinHash, MinHashLSH

    lsh = MinHashLSH(
        threshold=threshold,
        num_perm=num_perm
    )

    signatures = {}
    results = []

    for index, document in enumerate(documents):
        text = comparison_key(document.get("text", ""))
        words = text.split()

        if not words:
            continue

        if len(words) < shingle_size:
            shingles = set(words)
        else:
            shingles = {
                tuple(words[i:i + shingle_size])
                for i in range(len(words) - shingle_size + 1)
            }

        minhash = MinHash(num_perm=num_perm)

        for shingle in sorted(shingles):
            minhash.update(" ".join(shingle).encode("utf-8"))

        candidates = lsh.query(minhash)

        for candidate in candidates:
            previous_index = int(candidate)
            similarity = signatures[previous_index].jaccard(minhash)

            if similarity >= threshold:
                results.append({
                    "document_1": documents[previous_index],
                    "document_2": document,
                    "similarity": round(similarity, 4)
                })

        lsh.insert(str(index), minhash)
        signatures[index] = minhash

    return results
