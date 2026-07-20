"""Contract tests for ORM models (M3)."""

from shopmind.models import (
    ContentJob,
    Conversation,
    LlmCallLog,
    Message,
    Order,
    Product,
    PromptTemplate,
    ReviewJob,
)


def test_M3_models__table_names_defined():
    assert Product.__tablename__ == "products"
    assert Conversation.__tablename__ == "conversations"
    assert Message.__tablename__ == "messages"
    assert Order.__tablename__ == "orders"
    assert ReviewJob.__tablename__ == "review_jobs"
    assert ContentJob.__tablename__ == "content_jobs"
    assert PromptTemplate.__tablename__ == "prompt_templates"
    assert LlmCallLog.__tablename__ == "llm_call_logs"


def test_F_04_models__order_conversation_unique_constraint():
    """Order.conversation_id must be unique — enforced at DB/model level."""
    assert hasattr(Order, "__tablename__")
    # M3 implementation must add UniqueConstraint on conversation_id
    constraints = getattr(Order, "__table_args__", ())
    has_unique = any(
        getattr(c, "name", "") == "uq_orders_conversation_id" or "conversation_id" in str(c)
        for c in (constraints if isinstance(constraints, tuple) else (constraints,))
    )
    assert has_unique, "Order model must declare unique constraint on conversation_id"
