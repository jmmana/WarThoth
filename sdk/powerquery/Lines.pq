// One row per invoice line, joined to Invoices by document_id. It holds no document totals.
let
    Fields = {"line_number", "product_code", "description", "quantity", "unit", "unit_price",
        "discount", "taxable_base", "total"},
    Columns = {"document_id", "line_index"} & Fields,
    ToRows = (row as record) =>
        let
            invoice = if row[result] = null then null else Record.FieldOrDefault(row[result], "invoice"),
            lines = if invoice = null then {} else invoice[lines]
        in
            List.Transform(List.Positions(lines), (index) =>
                Record.FromList(
                    {row[document_id], index + 1}
                        & List.Transform(Fields, (name) => Record.FieldOrDefault(lines{index}, name)),
                    Columns)),
    Rows = Table.FromRecords(
        List.Combine(List.Transform(Table.ToRecords(ResultadosWarThoth), ToRows)), Columns),
    Typed = Table.TransformColumnTypes(Rows, {
        {"document_id", type text}, {"line_index", Int64.Type}, {"line_number", type text},
        {"product_code", type text}, {"description", type text}, {"unit", type text},
        {"quantity", type number}, {"unit_price", Currency.Type}, {"discount", Currency.Type},
        {"taxable_base", Currency.Type}, {"total", Currency.Type}}, "en-US")
in
    Typed
