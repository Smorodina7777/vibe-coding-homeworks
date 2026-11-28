import argparse
import csv
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile

from jinja2 import Environment, FileSystemLoader, select_autoescape
from xhtml2pdf import pisa

ROOT = Path(__file__).resolve().parent


def load_items(csv_path):
    items = []
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not {"product", "price", "qty"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain product, price, qty columns.")
        for row in reader:
            try:
                product = row["product"].strip()
                price = Decimal(row["price"])
                qty = int(row["qty"])
                if not product or not price.is_finite() or price < 0 or qty < 1:
                    raise ValueError
                if price != price.quantize(Decimal("0.01")):
                    raise ValueError
            except (AttributeError, TypeError, ValueError, InvalidOperation) as exc:
                raise ValueError(f"Invalid product, price or quantity on line {reader.line_num}.") from exc
            items.append(dict(product=product, price=price, qty=qty, subtotal=price * qty))
    if not items:
        raise ValueError("CSV has no items.")
    return items


def make_pdf(csv_path, pdf_path):
    items = load_items(csv_path)
    env = Environment(loader=FileSystemLoader(ROOT), autoescape=select_autoescape(["html"]))
    env.filters["money"] = lambda value: format(value, ",.2f")
    html = env.get_template("receipt.html").render(
        items=items, total=sum(item["subtotal"] for item in items)
    )
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=pdf_path.parent, suffix=".tmp", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            result = pisa.CreatePDF(html, dest=temp, encoding="utf-8")
        except Exception:
            temp.close()
            temp_path.unlink()
            raise
    try:
        if result.err:
            raise ValueError("HTML could not be rendered as PDF.")
        temp_path.replace(pdf_path)
    finally:
        temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Make a sample PDF receipt from CSV")
    parser.add_argument("csv", nargs="?", type=Path, default=ROOT / "items.csv")
    parser.add_argument("--no-open", action="store_true", help="Only create the PDF")
    args = parser.parse_args()
    pdf_path = ROOT / "output" / "receipt.pdf"
    try:
        make_pdf(args.csv, pdf_path)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(f"Created: {pdf_path}")
    if not args.no_open:
        import subprocess
        import sys
        try:
            if os.name == "nt":
                os.startfile(pdf_path)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(pdf_path)])
        except OSError:
            print("The PDF is saved. Open it in your PDF viewer.")


if __name__ == "__main__":
    main()
