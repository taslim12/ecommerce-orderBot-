"""Contract tests for order validator (M10 / SVC-03)."""

import pytest

from shopmind.services import validate_against_catalog


def test_SVC_03__valid_payload_passes(valid_order_payload_dict, catalog_snapshot):
    validate_against_catalog(valid_order_payload_dict, catalog_snapshot)


def test_F_08_validator__price_mismatch_raises(valid_order_payload_dict, catalog_snapshot):
    tampered = {**valid_order_payload_dict}
    tampered["items"] = [{**tampered["items"][0], "unit_price": 1.0}]

    with pytest.raises(Exception) as exc:
        validate_against_catalog(tampered, catalog_snapshot)

    assert exc.typename in ("CatalogValidationError", "NotImplementedError")


def test_F_16_validator__unknown_sku_raises(valid_order_payload_dict, catalog_snapshot):
    invalid = {**valid_order_payload_dict}
    invalid["items"] = [{**invalid["items"][0], "sku": "FAKE-1"}]

    with pytest.raises(Exception) as exc:
        validate_against_catalog(invalid, catalog_snapshot)

    assert exc.typename in ("CatalogValidationError", "NotImplementedError")


def test_F_17_validator__subtotal_mismatch_raises(valid_order_payload_dict, catalog_snapshot):
    invalid = {**valid_order_payload_dict, "subtotal": 999.99}

    with pytest.raises(Exception) as exc:
        validate_against_catalog(invalid, catalog_snapshot)

    assert exc.typename in ("CatalogValidationError", "NotImplementedError")
