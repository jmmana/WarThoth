"""CSS of one layout."""


def render_style_sheet(layout: dict) -> str:
    """Build the style sheet for the page size, fonts and structure of a layout."""
    accent = layout["accent"]
    padding = 14 if layout["width"] < 500 else 34
    return f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{layout['width']}px;padding:{padding}px;background:#fff;color:#111;
 font-family:{layout['font']};font-size:{layout['font_size']}px;line-height:1.35}}
.heading,.parties,.taxes,.totals,.lines,.row,.footer{{margin-bottom:14px}}
.title{{font-size:1.35em;font-weight:bold;color:{accent}}} .number{{font-size:1.15em;font-weight:bold}}
.name{{font-weight:bold;font-size:1.08em}} .caption{{font-weight:bold;color:{accent};text-transform:uppercase;
 font-size:.85em}}
.data span{{color:#444}}
.two_column{{display:flex;justify-content:space-between;gap:24px}}
.two_column>div{{flex:1}} .two_column .document{{text-align:right}}
.two_column .issuer .caption,.letterhead .caption,.centered .caption,.band .issuer .caption{{display:none}}
.letterhead,.centered{{text-align:center}}
.letterhead{{border-bottom:3px double {accent};padding-bottom:10px}} .letterhead .name{{font-size:1.9em;color:{accent}}}
.letterhead .document{{margin-top:10px}} .centered .document{{margin-top:8px;border-top:1px dashed #000;
 border-bottom:1px dashed #000;padding:6px 0}}
.band{{display:flex;gap:24px;justify-content:space-between;background:{accent};color:#fff;padding:16px}}
.band>div{{flex:1}} .band .title,.band .caption,.band .data span{{color:#fff}} .band .document{{text-align:right}}
.boxed{{display:flex;border:2px solid {accent}}} .boxed>div{{flex:1;padding:10px}}
.boxed .document{{border-left:2px solid {accent}}}
.title_left{{display:flex;flex-direction:column-reverse;gap:10px}}
.title_left .document{{border-bottom:2px solid {accent};padding-bottom:6px}}
.title_left .data{{display:flex;gap:18px;flex-wrap:wrap}}
.with-sidebar{{display:flex;gap:18px;align-items:flex-start}}
.with-sidebar>.sidebar{{width:232px;flex:none;border-right:4px solid {accent};padding-right:10px;
 overflow-wrap:anywhere}}
.with-sidebar>.content{{flex:1;min-width:0}} .sidebar .document{{margin-top:16px}}
.side_by_side{{display:flex;gap:20px}} .side_by_side>div{{flex:1}}
.stacked .party{{margin-bottom:8px}}
.receiver_first{{display:flex;gap:20px;flex-direction:row}} .receiver_first>div{{flex:1}}
.parties.table{{border:1px solid #888;padding:8px;margin-top:0}}
.row{{display:flex;justify-content:space-between;align-items:flex-start;gap:18px}}
.row>.taxes{{flex:1}} .row>.totals{{width:44%;flex:none}} .row>.spacer{{flex:1}}
table{{border-collapse:collapse;width:100%}} td,th{{padding:4px 5px;text-align:left;vertical-align:top}}
.lines td,.lines th{{white-space:nowrap}}
.lines td.col-description,.lines th{{white-space:normal}}
.lines td.col-description{{min-width:130px}}
.col-quantity,.col-unit_price,.col-discount,.col-base,.col-tax_amount,.col-line_total{{text-align:right!important}}
.grid td,.grid th{{border:1px solid #666}} .grid th{{background:#e8e8e8}}
.borderless th{{color:{accent};border-bottom:1px solid {accent}}}
.striped th{{background:{accent};color:#fff}} .striped tbody tr:nth-child(even){{background:#eee}}
.ruled td{{border-bottom:1px solid #aaa}} .ruled th{{border-top:2px solid #000;border-bottom:2px solid #000}}
.entry{{padding:5px 0;border-bottom:1px dashed #555}} .values{{display:flex;flex-wrap:wrap;column-gap:14px}}
.values i{{font-style:normal;color:#444}}
.cards .entry{{border:1px solid {accent};border-radius:6px;padding:6px 8px;margin-bottom:6px}}
.taxes table td,.taxes table th{{border-bottom:1px solid #bbb;white-space:nowrap}}
.taxes .table td:nth-child(n+3),.taxes .table th:nth-child(n+3),.taxes .rows td:last-child,
.taxes .rows_base td:last-child,.taxes .withholdings_only td:last-child{{text-align:right}}
.taxes .rows_base td:first-child{{white-space:normal}}
.total{{display:flex;justify-content:space-between;gap:12px;padding:3px 0}} .total b{{white-space:nowrap}}
.stack{{margin-left:auto;width:{'100%' if layout['width'] < 500 else '330px'}}}
.stack .grand_total{{border-top:2px solid {accent};font-size:1.2em}}
.boxes,.strip{{display:flex;flex-wrap:wrap;gap:8px}}
.boxes .total,.strip .total{{flex:1;flex-direction:column;border:1px solid {accent};padding:6px;gap:2px}}
.strip{{background:#f1f1f1;padding:6px}}
.footer{{font-size:.82em;color:#555;border-top:1px solid #999;padding-top:6px}}
"""
