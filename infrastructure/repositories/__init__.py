"""Repositories: one class per entity, all SQL lives here."""


def require_owner(user_id) -> str:
    """Every query over user-owned rows names its owner. A missing id is a bug in the caller; it must fail
    loudly instead of widening the query to every user's rows or attaching data to a default account."""
    if not user_id or not str(user_id).strip():
        raise ValueError("user_id is required: refusing to run a query that is not scoped to one user")
    return str(user_id)
