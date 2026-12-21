
from conftest import TestingSessionLocal

from helixcommerce.services.hybrid_retrieval import (
    retrieve_hybrid_knowledge_with_scores
)

from helixcommerce.services.retrieval_evaluation import (
    calculate_hit_rate,
    calculate_reciprocal_rank,
    calculate_precision_at_k,
    calculate_mrr,
    calculate_average_metric,
    evaluate_retrieval_quality,
    generate_query_wise_report
)


def test_evaluate_retrieval_quality():

    class MockDocument:
        def __init__(self, document_id):
            self.id = document_id

    evaluation_results = [
        {
            "query": "How many days does delivery take?",
            "type": "direct",
            "retrieved_documents": [
                MockDocument(2),
                MockDocument(1),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "query": "When will my parcel arrive?",
            "type": "indirect",
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(2),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "query": "When will I get my money back?",
            "type": "synonym",
            "retrieved_documents": [
                MockDocument(3),
                MockDocument(1),
                MockDocument(2)
            ],
            "expected_document_id": 3
        }
    ]

    report = evaluate_retrieval_quality(
        evaluation_results
    )

    assert report["hit_rate_at_1"] == 2 / 3
    assert report["hit_rate_at_3"] == 1.0
    assert report["precision_at_3"] == 1 / 3

    assert round(report["mrr"], 3) == 0.833

def test_direct_query_hit_rate_at_1(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "return"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "shipping"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=1,
            query="How many days does delivery usually take?",
            limit=5
        )

        documents = [
            item["document"] for item in results
        ]

        hit_rate = calculate_hit_rate(
            retrieved_documents=documents,
            expected_document_id=2,
            k=1
        )

        assert hit_rate == 1.0

    finally:
        db.close()
def test_indirect_query_hit_rate_at_3(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "return"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "shipping"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=1,
            query="When will my parcel arrive?",
            limit=5
        )

        documents = [
            item["document"] for item in results
        ]

        hit_rate = calculate_hit_rate(
            retrieved_documents=documents,
            expected_document_id=2,
            k=3
        )

        assert hit_rate == 1.0

    finally:
        db.close()
def test_synonym_query_reciprocal_rank(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "return"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "shipping"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Refund Policy",
            "content": "Approved refunds are processed within 5 to 7 business days.",
            "category": "refund"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=1,
            query="When will I get my money back?",
            limit=5
        )

        documents = [
            item["document"] for item in results
        ]

        reciprocal_rank = calculate_reciprocal_rank(
            retrieved_documents=documents,
            expected_document_id=3
        )

        assert reciprocal_rank > 0

    finally:
        db.close()
def test_direct_query_precision_at_3(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "return"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "shipping"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Refund Policy",
            "content": "Approved refunds are processed within 5 to 7 business days.",
            "category": "refund"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=1,
            query="How many days does delivery usually take?",
            limit=3
        )

        documents = [
            item["document"] for item in results
        ]

        precision = calculate_precision_at_k(
            retrieved_documents=documents,
            relevant_document_ids={2},
            k=3
        )

        assert precision > 0

    finally:
        db.close()
def test_mean_reciprocal_rank_across_queries(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "return"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "shipping"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Refund Policy",
            "content": "Approved refunds are processed within 5 to 7 business days.",
            "category": "refund"
        }
    )

    db = TestingSessionLocal()

    try:
        queries = [
            ("How many days does delivery take?", 2),
            ("When will my parcel arrive?", 2),
            ("When will I get my money back?", 3)
        ]

        reciprocal_ranks = []

        for query, expected_id in queries:

            results = retrieve_hybrid_knowledge_with_scores(
                db=db,
                business_id=1,
                query=query,
                limit=5
            )

            documents = [
                item["document"] for item in results
            ]

            rr = calculate_reciprocal_rank(
                retrieved_documents=documents,
                expected_document_id=expected_id
            )

            reciprocal_ranks.append(rr)

        mrr = calculate_mrr(reciprocal_ranks)

        assert mrr > 0

    finally:
        db.close()
def test_overall_hit_rate_across_queries():

    hit_scores = [
        1.0,
        1.0,
        0.0,
        1.0
    ]

    overall_hit_rate = calculate_average_metric(hit_scores)

    assert round(overall_hit_rate, 3) == 0.750
def test_evaluate_retrieval_quality():

    class MockDocument:
        def __init__(self, document_id):
            self.id = document_id

    evaluation_results = [
        {
            "retrieved_documents": [
                MockDocument(2),
                MockDocument(1),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(2),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "retrieved_documents": [
                MockDocument(3),
                MockDocument(1),
                MockDocument(2)
            ],
            "expected_document_id": 3
        }
    ]

    report = evaluate_retrieval_quality(
        evaluation_results
    )

    assert report["hit_rate_at_1"] == 2 / 3
    assert report["hit_rate_at_3"] == 1.0
    assert report["precision_at_3"] == 1 / 3

    assert round(report["mrr"], 3) == 0.833
def test_evaluate_retrieval_quality_with_empty_results():

    report = evaluate_retrieval_quality([])

    assert report == {
        "hit_rate_at_1": 0.0,
        "hit_rate_at_3": 0.0,
        "precision_at_3": 0.0,
        "mrr": 0.0
    }
def test_evaluate_retrieval_quality_with_irrelevant_query():

    class MockDocument:
        def __init__(self, document_id):
            self.id = document_id

    evaluation_results = [
        {
            "retrieved_documents": [
                MockDocument(2),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(3)
            ],
            "expected_document_id": None
        }
    ]

    report = evaluate_retrieval_quality(
        evaluation_results
    )

    assert report["hit_rate_at_1"] == 1.0
    assert report["hit_rate_at_3"] == 1.0
    assert report["precision_at_3"] == 1 / 3
    assert report["mrr"] == 1.0

def test_generate_query_wise_report():

    class MockDocument:
        def __init__(self, document_id):
            self.id = document_id

    evaluation_results = [
        {
            "query": "When will my parcel arrive?",
            "type": "indirect",
            "retrieved_documents": [
                MockDocument(2),
                MockDocument(1),
                MockDocument(3)
            ],
            "expected_document_id": 2
        },
        {
            "query": "How do I repair my laptop?",
            "type": "irrelevant",
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(3)
            ],
            "expected_document_id": None
        },
        {
            "query": "When will my refund arrive?",
            "type": "synonym",
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(2),
                MockDocument(3)
            ],
            "expected_document_id": 3
        },
        {
            "query": "Where can I exchange a damaged product?",
            "type": "indirect",
            "retrieved_documents": [
                MockDocument(1),
                MockDocument(2),
                MockDocument(3)
            ],
            "expected_document_id": 4
        }

    ]

    report = generate_query_wise_report(evaluation_results)

    assert len(report) == 4

    assert report[0]["status"] == "successful"
    assert report[0]["hit_rate_at_1"] == 1.0

    assert report[1]["status"] == "irrelevant_query"
    assert report[1]["reciprocal_rank"] is None

    assert report[2]["status"] == "successful"
    assert report[2]["hit_rate_at_3"] == 1.0
    assert report[2]["reciprocal_rank"] == 1 / 3
    assert len(report) == 4

    assert report[3]["status"] == "weak"
    assert report[3]["hit_rate_at_3"] == 0.0
    assert report[3]["reciprocal_rank"] == 0.0
