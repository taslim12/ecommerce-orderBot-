"""Seed product catalog (M23). Idempotent upsert by SKU."""

from __future__ import annotations

import asyncio
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sqlalchemy import select

from shopmind.db.session import get_session_factory
from shopmind.models import Product


def _item(
    sku: str,
    name: str,
    price: Decimal,
    variants: list[dict[str, str]],
    category: str,
) -> dict:
    return {
        "sku": sku,
        "name": name,
        "price": price,
        "variants": variants,
        "category": category,
    }


def build_catalog() -> list[dict]:
    """100 SKUs across 13 product families (6–9 variants each)."""
    catalog: list[dict] = []

    # 1. Classic Hoodie — 9 (3 colors × 3 sizes)
    hoodie_colors = [("BLU", "Blue"), ("GRY", "Gray"), ("BLK", "Black")]
    apparel_sizes = [("S", "S"), ("M", "M"), ("L", "L")]
    for color_code, color_name in hoodie_colors:
        for size_code, size_name in apparel_sizes:
            catalog.append(
                _item(
                    f"HD-{color_code}-{size_code}",
                    "Classic Hoodie",
                    Decimal("49.99"),
                    [{"label": "size", "value": size_name}, {"label": "color", "value": color_name}],
                    "apparel",
                )
            )

    # 2. Essential Cotton Tee — 9
    tee_colors = [("WHT", "White"), ("BLK", "Black"), ("NVY", "Navy")]
    for color_code, color_name in tee_colors:
        for size_code, size_name in apparel_sizes:
            catalog.append(
                _item(
                    f"TS-{color_code}-{size_code}",
                    "Essential Cotton Tee",
                    Decimal("24.99"),
                    [{"label": "size", "value": size_name}, {"label": "color", "value": color_name}],
                    "apparel",
                )
            )

    # 3. Slim Fit Jeans — 9 (3 waist × 3 length)
    waists = ["30", "32", "34"]
    lengths = ["30", "32", "34"]
    for waist in waists:
        for length in lengths:
            catalog.append(
                _item(
                    f"JN-IND-{waist}{length}",
                    "Slim Fit Jeans",
                    Decimal("69.99"),
                    [{"label": "waist", "value": waist}, {"label": "length", "value": length}],
                    "apparel",
                )
            )

    # 4. Trail Runner Sneakers — 8 sizes
    for size in ["7", "8", "9", "10", "11", "12", "13", "14"]:
        catalog.append(
            _item(
                f"SN-TR-{size}",
                "Trail Runner Sneakers",
                Decimal("89.99"),
                [{"label": "size", "value": size}],
                "footwear",
            )
        )

    # 5. Urban Canvas Sneakers — 8 sizes
    for size in ["7", "8", "9", "10", "11", "12", "13", "14"]:
        catalog.append(
            _item(
                f"SN-UR-{size}",
                "Urban Canvas Sneakers",
                Decimal("59.99"),
                [{"label": "size", "value": size}],
                "footwear",
            )
        )

    # 6. Performance Running Shorts — 9
    short_colors = [("BLK", "Black"), ("GRY", "Gray"), ("BLU", "Blue")]
    for color_code, color_name in short_colors:
        for size_code, size_name in apparel_sizes:
            catalog.append(
                _item(
                    f"RS-{color_code}-{size_code}",
                    "Performance Running Shorts",
                    Decimal("34.99"),
                    [{"label": "size", "value": size_name}, {"label": "color", "value": color_name}],
                    "apparel",
                )
            )

    # 7. Fleece Zip Jacket — 8 (2 colors × 4 sizes)
    jacket_colors = [("CHR", "Charcoal"), ("OLV", "Olive")]
    jacket_sizes = [("S", "S"), ("M", "M"), ("L", "L"), ("XL", "XL")]
    for color_code, color_name in jacket_colors:
        for size_code, size_name in jacket_sizes:
            catalog.append(
                _item(
                    f"FZ-{color_code}-{size_code}",
                    "Fleece Zip Jacket",
                    Decimal("79.99"),
                    [{"label": "size", "value": size_name}, {"label": "color", "value": color_name}],
                    "apparel",
                )
            )

    # 8. Leather Weekender Bag — 6 colors
    bag_colors = [
        ("BRN", "Brown"),
        ("BLK", "Black"),
        ("TAN", "Tan"),
        ("NVY", "Navy"),
        ("OLV", "Olive"),
        ("GRY", "Gray"),
    ]
    for color_code, color_name in bag_colors:
        catalog.append(
            _item(
                f"BK-LEA-{color_code}",
                "Leather Weekender Bag",
                Decimal("129.99"),
                [{"label": "color", "value": color_name}],
                "accessories",
            )
        )

    # 9. Baseball Cap — 7 colors
    cap_colors = [
        ("NVY", "Navy"),
        ("BLK", "Black"),
        ("WHT", "White"),
        ("RED", "Red"),
        ("GRN", "Green"),
        ("GRY", "Gray"),
        ("KH", "Khaki"),
    ]
    for color_code, color_name in cap_colors:
        catalog.append(
            _item(
                f"CP-BASE-{color_code}",
                "Baseball Cap",
                Decimal("19.99"),
                [{"label": "color", "value": color_name}],
                "accessories",
            )
        )

    # 10. Wool Winter Scarf — 6 colors
    scarf_colors = [
        ("GRY", "Gray"),
        ("NVY", "Navy"),
        ("BUR", "Burgundy"),
        ("CRE", "Cream"),
        ("BLK", "Black"),
        ("GRN", "Forest Green"),
    ]
    for color_code, color_name in scarf_colors:
        catalog.append(
            _item(
                f"SC-WOOL-{color_code}",
                "Wool Winter Scarf",
                Decimal("34.99"),
                [{"label": "color", "value": color_name}],
                "accessories",
            )
        )

    # 11. Insulated Water Bottle — 6 variants
    bottle_variants = [
        ("500", "500ml", Decimal("24.99")),
        ("750", "750ml", Decimal("27.99")),
        ("1L", "1L", Decimal("29.99")),
        ("BLK", "Black 1L", Decimal("31.99")),
        ("BLU", "Blue 1L", Decimal("31.99")),
        ("RED", "Red 1L", Decimal("31.99")),
    ]
    for code, label, price in bottle_variants:
        catalog.append(
            _item(
                f"WB-CAN-{code}",
                "Insulated Water Bottle",
                price,
                [{"label": "capacity", "value": label}],
                "gear",
            )
        )

    # 12. Canvas Belt — 7 waist sizes
    for waist in ["28", "30", "32", "34", "36", "38", "40"]:
        catalog.append(
            _item(
                f"BT-CNV-{waist}",
                "Canvas Belt",
                Decimal("22.99"),
                [{"label": "waist", "value": waist}],
                "accessories",
            )
        )

    # 13. Polarized Sunglasses — 8 frame colors
    frame_colors = [
        ("BLK", "Black"),
        ("TORT", "Tortoise"),
        ("GUN", "Gunmetal"),
        ("GLD", "Gold"),
        ("SLV", "Silver"),
        ("AMB", "Amber"),
        ("CLR", "Clear"),
        ("NVY", "Navy"),
    ]
    for color_code, color_name in frame_colors:
        catalog.append(
            _item(
                f"SG-POL-{color_code}",
                "Polarized Sunglasses",
                Decimal("39.99"),
                [{"label": "frame", "value": color_name}],
                "accessories",
            )
        )

    assert len(catalog) == 100, f"expected 100 SKUs, got {len(catalog)}"
    skus = [p["sku"] for p in catalog]
    assert len(skus) == len(set(skus)), "duplicate SKUs in catalog"
    return catalog


CATALOG = build_catalog()


async def seed_catalog() -> int:
    factory = get_session_factory()
    inserted = 0
    async with factory() as session:
        for item in CATALOG:
            existing = await session.scalar(select(Product).where(Product.sku == item["sku"]))
            if existing is None:
                session.add(
                    Product(
                        sku=item["sku"],
                        name=item["name"],
                        price=item["price"],
                        variants=item["variants"],
                        category=item["category"],
                        active=True,
                    )
                )
                inserted += 1
        await session.commit()
    return inserted


def main() -> None:
    count = asyncio.run(seed_catalog())
    print(f"seed_catalog: {count} new product(s), {len(CATALOG)} total SKUs defined")


if __name__ == "__main__":
    main()
