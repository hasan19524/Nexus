from schemas.context import ContextObject


class Ranker:
    """Sorts and filters retrieved context to Top K."""

    def rank(self, results: list[ContextObject], top_k: int = 4) -> list[ContextObject]:
        # Sort by score descending (highest relevance first)
        sorted_results = sorted(
            results, key=lambda x: x.score if x.score else 0, reverse=True
        )

        # Return top K
        return sorted_results[:top_k]


ranker = Ranker()
