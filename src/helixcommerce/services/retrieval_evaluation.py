def calculate_hit_rate(
    retrieved_documents,
    expected_document_id,
    k=3
):
    """
    Check whether the expected document appears
    within the top K retrieved results.
    """

    if k <= 0:
        return 0.0

    top_results = retrieved_documents[:k]

    for document in top_results:
        if document.id == expected_document_id:
            return 1.0

    return 0.0
def calculate_reciprocal_rank(
    retrieved_documents,
    expected_document_id
):
    """
    Calculate reciprocal rank of the expected document.
    """

    for rank, document in enumerate(
        retrieved_documents,
        start=1
    ):
        if document.id == expected_document_id:
            return 1.0 / rank

    return 0.0
def calculate_precision_at_k(
    retrieved_documents,
    relevant_document_ids,
    k=3
):
    """
    Calculate precision among the top K retrieved documents.
    """

    if k <= 0:
        return 0.0

    top_results = retrieved_documents[:k]

    if not top_results:
        return 0.0

    relevant_count = sum(
        1 for document in top_results
        if document.id in relevant_document_ids
    )

    return relevant_count / len(top_results)
def calculate_mrr(reciprocal_ranks):
    """
    Calculate Mean Reciprocal Rank across multiple queries.
    """

    if not reciprocal_ranks:
        return 0.0

    return sum(reciprocal_ranks) / len(reciprocal_ranks)
def calculate_average_metric(scores):
    """
    Calculate the average evaluation score
    across multiple queries.
    """

    if not scores:
        return 0.0

    return sum(scores) / len(scores)
def evaluate_retrieval_quality(
    evaluation_results,
    k=3
):
    """
    Evaluate retrieval quality across multiple queries.
    """

    if not evaluation_results:
        return {
            "hit_rate_at_1": 0.0,
            "hit_rate_at_3": 0.0,
            "precision_at_3": 0.0,
            "mrr": 0.0
        }

    hit_rate_at_1_scores = []
    hit_rate_at_3_scores = []
    precision_scores = []
    reciprocal_ranks = []

    for result in evaluation_results:

        retrieved_documents = result["retrieved_documents"]
        expected_document_id = result["expected_document_id"]

        if expected_document_id is None:
            continue

        hit_rate_at_1_scores.append(
            calculate_hit_rate(
                retrieved_documents,
                expected_document_id,
                k=1
            )
        )

        hit_rate_at_3_scores.append(
            calculate_hit_rate(
                retrieved_documents,
                expected_document_id,
                k=3
            )
        )

        precision_scores.append(
            calculate_precision_at_k(
                retrieved_documents,
                {expected_document_id},
                k=k
            )
        )

        reciprocal_ranks.append(
            calculate_reciprocal_rank(
                retrieved_documents,
                expected_document_id
            )
        )

    return {
        "hit_rate_at_1": calculate_average_metric(
            hit_rate_at_1_scores
        ),
        "hit_rate_at_3": calculate_average_metric(
            hit_rate_at_3_scores
        ),
        "precision_at_3": calculate_average_metric(
            precision_scores
        ),
        "mrr": calculate_mrr(
            reciprocal_ranks
        )
    }