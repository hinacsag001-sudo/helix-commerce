from helixcommerce.services.retrieval_evaluation import (
    calculate_hit_rate,
    calculate_reciprocal_rank,
    calculate_precision_at_k,
    calculate_mrr,
    calculate_average_metric
)
from helixcommerce.services.retrieval_evaluation import (
    calculate_hit_rate,
    calculate_reciprocal_rank,
    calculate_precision_at_k,
    calculate_mrr
)
from helixcommerce.services.retrieval_evaluation import (
    calculate_hit_rate,
    calculate_reciprocal_rank,
    calculate_precision_at_k
)
from helixcommerce.services.retrieval_evaluation import (
    calculate_hit_rate,
    calculate_reciprocal_rank
)



class MockDocument:
    def __init__(self, document_id):
        self.id = document_id


def test_hit_rate_when_document_is_at_rank_1():

    documents = [
        MockDocument(1),
        MockDocument(2),
        MockDocument(3)
    ]

    result = calculate_hit_rate(
        documents,
        expected_document_id=1,
        k=3
    )

    assert result == 1.0


def test_hit_rate_when_document_is_outside_top_k():

    documents = [
        MockDocument(1),
        MockDocument(2),
        MockDocument(3)
    ]

    result = calculate_hit_rate(
        documents,
        expected_document_id=4,
        k=3
    )

    assert result == 0.0


def test_reciprocal_rank_at_rank_2():

    documents = [
        MockDocument(1),
        MockDocument(2),
        MockDocument(3)
    ]

    result = calculate_reciprocal_rank(
        documents,
        expected_document_id=2
    )

    assert result == 0.5


def test_reciprocal_rank_when_document_not_found():

    documents = [
        MockDocument(1),
        MockDocument(2)
    ]

    result = calculate_reciprocal_rank(
        documents,
        expected_document_id=3
    )

    assert result == 0.0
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
def test_precision_at_k_with_relevant_documents():

    documents = [
        MockDocument(1),
        MockDocument(2),
        MockDocument(3)
    ]

    result = calculate_precision_at_k(
        documents,
        relevant_document_ids={1, 2},
        k=3
    )

    assert result == 2 / 3


def test_precision_at_k_with_no_relevant_documents():

    documents = [
        MockDocument(1),
        MockDocument(2),
        MockDocument(3)
    ]

    result = calculate_precision_at_k(
        documents,
        relevant_document_ids={4, 5},
        k=3
    )

    assert result == 0.0


def test_precision_at_k_with_invalid_k():

    documents = [
        MockDocument(1),
        MockDocument(2)
    ]

    result = calculate_precision_at_k(
        documents,
        relevant_document_ids={1},
        k=0
    )

    assert result == 0.0
def test_mrr_with_multiple_queries():

    reciprocal_ranks = [1.0, 0.5, 0.3333333333]

    result = calculate_mrr(reciprocal_ranks)

    assert round(result, 3) == 0.611


def test_mrr_with_all_zero_scores():

    reciprocal_ranks = [0.0, 0.0, 0.0]

    result = calculate_mrr(reciprocal_ranks)

    assert result == 0.0


def test_mrr_with_empty_list():

    result = calculate_mrr([])

    assert result == 0.0
def test_average_metric_with_scores():

    scores = [1.0, 0.0, 1.0]

    result = calculate_average_metric(scores)

    assert round(result, 3) == 0.667


def test_average_metric_with_all_zero_scores():

    scores = [0.0, 0.0, 0.0]

    result = calculate_average_metric(scores)

    assert result == 0.0


def test_average_metric_with_empty_list():

    result = calculate_average_metric([])

    assert result == 0.0