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

    relevant_count = sum(
        1 for document in top_results
        if document.id in relevant_document_ids
    )

    return relevant_count / k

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
            f"precision_at_{k}": 0.0,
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
        f"precision_at_{k}": calculate_average_metric(
            precision_scores
        ),
        "mrr": calculate_mrr(
            reciprocal_ranks
        )
    }
def generate_query_wise_report(evaluation_results):

    query_reports = []

    for result in evaluation_results:

        retrieved_documents = result["retrieved_documents"]
        expected_document_id = result["expected_document_id"]

        retrieved_ids = [
            document.id for document in retrieved_documents
        ]

        if expected_document_id is None:
            status = "irrelevant_query"
            hit_rate_at_1 = None
            hit_rate_at_3 = None
            reciprocal_rank = None

        else:
            hit_rate_at_1 = calculate_hit_rate(
                retrieved_documents,
                expected_document_id,
                k=1
            )

            hit_rate_at_3 = calculate_hit_rate(
                retrieved_documents,
                expected_document_id,
                k=3
            )

            reciprocal_rank = calculate_reciprocal_rank(
                retrieved_documents,
                expected_document_id
            )

            status = (
                "successful"
                if hit_rate_at_3 == 1.0
                else "weak"
            )

        query_reports.append({
            "query": result.get("query", "Unknown query"),
            "type": result.get("type", "unknown"),
            "expected_document_id": expected_document_id,
            "retrieved_document_ids": retrieved_ids,
            "hit_rate_at_1": hit_rate_at_1,
            "hit_rate_at_3": hit_rate_at_3,
            "reciprocal_rank": reciprocal_rank,
            "status": status
        })

    return query_reports