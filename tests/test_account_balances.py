"""Tests for the Account Balances resource."""

from __future__ import annotations

import json
from decimal import Decimal

import respx
from httpx import Response

from finwise import FinWise


class TestAccountBalancesAggregated:
    """Tests for account_balances.aggregated()."""

    def test_aggregated_asks_for_the_net_worth_series_the_app_shows(
        self,
        client: FinWise,
        mock_api: respx.Router,
    ) -> None:
        """The request takes one balance per account per day, as the app does."""
        route = mock_api.get("/account-balances/aggregated3").mock(
            return_value=Response(200, json=[])
        )

        client.account_balances.aggregated(currency="ZAR")

        params = route.calls.last.request.url.params
        assert params["currencyCode"] == "ZAR"
        assert params["splitByTransactionType"] == "false"
        assert json.loads(params["filters"]) == {
            "excludeExcluded": True,
            "forAccounts": True,
            "latestBy": ["day", "accountId"],
        }

    def test_aggregated_returns_each_snapshot_in_the_requested_currency(
        self,
        client: FinWise,
        mock_api: respx.Router,
    ) -> None:
        """Each snapshot holds the net worth on that day, in the requested currency."""
        mock_api.get("/account-balances/aggregated3").mock(
            return_value=Response(
                200,
                json=[
                    {
                        "date": "2026-12-10T00:00:00.000Z",
                        "accountId": None,
                        "amount": 1234.5678,
                        "transactionType": None,
                    },
                    {
                        "date": "2026-12-11T00:00:00.000Z",
                        "accountId": None,
                        "amount": 1250.75,
                        "transactionType": None,
                    },
                ],
            )
        )

        snapshots = client.account_balances.aggregated(currency="ZAR")

        assert [s.date.day for s in snapshots] == [10, 11]
        assert snapshots[-1].value == Decimal("1250.75")
        assert snapshots[-1].currency == "ZAR"
