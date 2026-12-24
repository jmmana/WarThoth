"""Designs that only documents with contrast cases use; three are reserved for validation."""

_FULL_TOTALS = ("subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total")
_SHARED_CSS = """
.column{display:flex;flex-direction:column;flex:1;min-width:0}
.paired{display:flex;gap:20px} .paired>div{flex:1}
.row>.party,.row>.document,.row>.lines{flex:1;min-width:0}
.party,.document{margin-bottom:12px}
"""


def _build_layout(identifier: str, split: str, css: str, **options) -> dict:
    """Complete a design with the default options."""
    layout = {
        "id": identifier, "split": split, "width": 794, "height": 1123, "font": "Arial, sans-serif",
        "font_size": 12, "header": "split", "parties": "side_by_side", "table": "grid",
        "columns": ("description", "quantity", "unit_price", "base"),
        "sections": ("document", ("issuer", "receiver"), "table", "taxes", "totals", "footer"),
        "summary": "table", "totals": _FULL_TOTALS, "totals_style": "stack", "number_style": "latin",
        "decimals": 0, "symbol": "$ ", "date_style": "slash", "wording": 0, "accent": "#1f3a5f",
        "has_due_date": True, "has_purchase_order": True, "has_currency": True, "has_net_payable": False,
        "has_blank_zero_discount": False, "line_limit": 40, "keeps_design": True, "css": _SHARED_CSS + css,
    }
    layout.update(options)
    return layout


def list_contrast_layouts() -> list[dict]:
    """List the added designs with the split each is reserved for."""
    return [
        _build_layout(
            "summary_page", "train", """
.document{border-bottom:6px solid #222;padding-bottom:8px;margin-bottom:14px} .title{font-size:1.8em}
""", font="'Gill Sans', sans-serif", font_size=13, table="ruled", has_net_payable=True,
            columns=("number", "code", "description", "quantity", "unit_price", "line_total"),
            sections=("document", ("issuer", "receiver"), "table", "new_page", "taxes", "totals", "footer")),
        _build_layout(
            "landscape_split", "train", """
.row>.column.side{flex:none} .data{display:flex;flex-wrap:wrap;gap:2px 14px}
.row>.document{text-align:right}
""", width=1123, height=794, font="Tahoma, sans-serif", font_size=11, table="striped",
            columns=("number", "code", "description", "unit", "quantity", "unit_price", "discount", "base", "tax",
                     "line_total"),
            sections=(("issuer", "receiver", "document"), "table", ("taxes", "totals"), "footer")),
        _build_layout(
            "dense_ledger", "train", """
td,th{padding:1px 3px} .lines td,.lines th{border:1px solid #000} .party{border:1px solid #000;padding:4px}
.row{gap:6px} .document .data{display:flex;flex-wrap:wrap;gap:0 16px}
""", font="'Arial Narrow', sans-serif", font_size=10,
            columns=("code", "quantity", "unit", "description", "unit_price", "discount", "base", "tax",
                     "tax_amount", "line_total"),
            sections=(("issuer", "receiver"), "document", "table", ("taxes", "totals"), "footer")),
        _build_layout(
            "twin_header", "train", """
.row>.party{border-right:1px solid #999;padding-right:10px} .row>.document{text-align:right}
.receiver_box{border:2px solid #1f3a5f;border-radius:10px;padding:10px;margin-bottom:14px}
""", font="'Lucida Grande', sans-serif", font_size=11, table="borderless", summary="rows_base",
            columns=("description", "unit_price", "quantity", "line_total"),
            sections=(("issuer", "document"), "receiver_box", "table", "totals", "taxes", "footer")),
        _build_layout(
            "minimal_air", "train", """
body{padding:64px} .title{font-weight:normal;font-size:2.4em} .caption{color:#999;font-weight:normal}
.footer{border:0} .lines th{font-weight:normal;color:#999;border-bottom:1px solid #ccc} td{padding:9px 5px}
""", font="'Helvetica Neue', Helvetica, sans-serif", font_size=13, table="plain", summary="rows",
            columns=("description", "quantity", "base"), accent="#111111",
            sections=("document", "issuer", "receiver", "table", "totals", "taxes", "footer"),
            has_purchase_order=False),
        _build_layout(
            "letter_style", "train", """
body{padding:60px} .document{text-align:right;margin-bottom:24px} .title{font-size:1.1em}
.party .caption{display:none} .receiver{margin-bottom:18px} .issuer{margin:40px 0 14px;text-align:left}
.lines th{border-bottom:1px solid #000} .lines td{border-bottom:1px dotted #999}
""", font="'Baskerville', serif", font_size=14, table="plain", summary="rows", date_style="long",
            columns=("quantity", "description", "unit_price", "line_total"), wording=1,
            sections=("document", "receiver", "intro", "table", "totals", "taxes", "issuer", "footer")),
        _build_layout(
            "typewriter", "train", """
.title,.caption{color:#000} .document,.table_rule{border-bottom:2px dashed #000}
.document{margin-bottom:14px;padding-bottom:6px} .lines th,.lines td{border-bottom:1px dashed #000}
""", font="'Courier New', monospace", font_size=12, table="plain", summary="rows_base",
            columns=("number", "description", "quantity", "unit", "unit_price", "base"), symbol="$",
            sections=("issuer", "document", "receiver", "table", "taxes", "totals", "footer")),
        _build_layout(
            "footer_issuer", "train", """
.document{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:16px;gap:20px}
.title{font-size:2em} .issuer{background:#222;color:#fff;padding:14px;margin-bottom:14px}
.issuer .caption{color:#fff}
""", font="'Trebuchet MS', sans-serif", table="striped", accent="#a34700",
            columns=("description", "code", "quantity", "unit_price", "base"),
            sections=("document", "receiver", "table", ("taxes", "totals"), "issuer", "footer")),
        _build_layout(
            "totals_left", "train", """
.row>.totals{order:-1} .row>.taxes{flex:1} .document{text-align:center;margin-bottom:14px}
.stack .grand_total{background:#111;color:#fff;padding:8px;border:0;font-size:1.3em}
""", font="'Optima', sans-serif", font_size=13, table="ruled",
            columns=("quantity", "description", "discount", "unit_price", "tax", "base"),
            sections=(("issuer", "receiver"), "document", "table", ("taxes", "totals"), "footer")),
        _build_layout(
            "card_panels", "train", """
.row>.party{background:#eef2f7;border-radius:12px;padding:12px}
.document{background:#1f3a5f;color:#fff;border-radius:12px;padding:12px;margin-bottom:14px}
.document .title,.document .data span{color:#fff} .document .data{display:flex;flex-wrap:wrap;gap:2px 18px}
.total{border-bottom:1px solid #ccd}
""", font="'Futura', sans-serif", table="borderless", summary="rows",
            columns=("description", "tax", "quantity", "unit_price", "line_total"),
            sections=("document", ("receiver", "issuer"), "table", "totals", "taxes", "footer")),
        _build_layout(
            "right_issuer", "train", """
.row>.issuer{text-align:right} .issuer .caption{display:none} .issuer .name{font-size:1.6em}
.receiver{border-top:1px solid #000;border-bottom:1px solid #000;padding:8px 0;margin-bottom:14px}
""", font="'Didot', 'Times New Roman', serif", font_size=13, table="ruled", date_style="month",
            columns=("code", "description", "unit_price", "quantity", "tax_amount", "line_total"),
            sections=(("document", "issuer"), "receiver", "table", "taxes", "totals", "footer")),
        _build_layout(
            "total_hero", "train", """
.row>.totals{width:52%} .stack{width:100%} .grand_total{font-size:2em!important}
.row>.document{border-left:10px solid #0b6e4f;padding-left:10px}
""", font="'Avenir Next', sans-serif", table="striped", accent="#0b6e4f",
            columns=("quantity", "unit", "description", "unit_price", "line_total"),
            sections=(("document", "totals"), ("issuer", "receiver"), "table", "taxes", "footer")),
        _build_layout(
            "form_grid", "validation", """
.document,.party,.taxes{border:1.5px solid #000;padding:6px} .row{gap:0;margin-bottom:0}
.row>.party{border-top:0} .row>.party+.party{border-left:0}
.document .data{display:grid;grid-template-columns:1fr 1fr;gap:0;margin-top:6px}
.document .data>div{border:1px solid #000;padding:4px} .parties_row{margin-bottom:14px}
.document{margin-bottom:0} .lines th{background:#000;color:#fff} .lines td{border:1px solid #000}
""", font="'Verdana', sans-serif", font_size=11, table="grid", accent="#000000",
            columns=("number", "description", "unit", "quantity", "unit_price", "discount", "line_total"),
            sections=("document", ("issuer", "receiver"), "table", "taxes", "totals", "footer")),
        _build_layout(
            "parties_bottom", "validation", """
.document{display:flex;flex-direction:row-reverse;justify-content:space-between;gap:20px;margin-bottom:18px;
 border-bottom:4px double #6b3300;padding-bottom:10px}
.parties_end{border-top:4px double #6b3300;padding-top:10px}
""", font="'American Typewriter', serif", table="ruled", accent="#6b3300", date_style="dash",
            columns=("description", "code", "unit_price", "quantity", "base"),
            sections=("document", "table", "totals", "taxes", ("receiver", "issuer"), "footer")),
        _build_layout(
            "side_rail", "validation", """
.row>.column.rail{flex:none} .row>.lines{flex:1}
.row>.column{width:250px;flex:none;background:#f3f0f7;padding:8px}
.column .totals{width:100%} .column .stack{width:100%} .column .taxes td{white-space:normal;padding:3px 2px}
.column .taxes{font-size:.85em}
""", font="'Charter', Georgia, serif", table="borderless", summary="rows", accent="#4b2e83",
            columns=("description", "quantity", "base"),
            sections=(("issuer", "document"), "receiver", ("table", ["totals", "taxes"]), "footer")),
    ]
