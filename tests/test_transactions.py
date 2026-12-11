"""Tests for the Transactions resource."""

from __future__ import annotations

from typing import Any

import respx
from httpx import Response

from finwise import FinWise


class TestTransactionsList:
    """Tests for transactions.list()."""

    def test_list_reads_the_category_of_each_transaction(
        self,
        client: FinWise,
        mock_api: respx.Router,
        sample_transaction: dict[str, Any],
    ) -> None:
        """Each transaction carries the category the API assigned to it."""
        mock_api.get("/transactions").mock(
            return_value=Response(200, json=[sample_transaction])
        )

        transactions = client.transactions.list()

        assert transactions.data[0].category_id == "cat_groceries"

    def test_list_leaves_an_uncategorised_transaction_without_a_category(
        self,
        client: FinWise,
        mock_api: respx.Router,
        sample_transaction: dict[str, Any],
    ) -> None:
        """A transaction the API has not categorised has no category."""
        uncategorised = {**sample_transaction, "transactionCategoryId": None}
        mock_api.get("/transactions").mock(
            return_value=Response(200, json=[uncategorised])
        )

        transactions = client.transactions.list()

        assert transactions.data[0].category_id is None
