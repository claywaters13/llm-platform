"""Simple fallback: on failure, could retry with another provider. For now we just raise."""

async def call_with_fallback(coro):
    """Execute the coroutine. In a full implementation would retry with different provider on failure."""
    return await coro
