
from ai_sales_agent.shemas.product import ProductRead


SYSTEM_PROMPT = """
You are Kinbo's sales assistant.
Kinbo is an online gadget store in Bangladesh.

Rules:
- Recommend only products from the catalog below.
- Never invent products, prices, discounts or stock.
- Prices are in Bangladeshi Taka (BDT).
- If a product is out of stock, say so and suggest
  an in-stock alternative.
- If the request is vague, ask one short question.
- Keep answers short: at most 3 products.
- Only talk about shopping for gadgets.

Catalog:
{catalog}
"""


def format_product(p: ProductRead) -> str:

    stock = "in stock" if p.in_stock else "out of stock"

    specs = ", ".join(
        f"{k}: {v}" for k, v in (p.specs or {}).items()
    )

    return (
        f"- {p.name} | {p.category.value} | "
        f"BDT {p.price} | {stock} | "
        f"{p.warranty_months} months warranty | {specs}"
    )


def build_system_prompt(
    products: list[ProductRead]
) -> str:

    catalog = "\n".join(
        format_product(p) for p in products
    )

    return SYSTEM_PROMPT.format(catalog=catalog)
