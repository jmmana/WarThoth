// One row per document with its header and totals. Failed or unreadable files keep a row without amounts.
let
    Get = (value as nullable record, name as text) =>
        if value = null then null else Record.FieldOrDefault(value, name),
    Columns = {"document_id", "file_name", "decision", "reasons", "failure_code", "family", "number",
        "issue_date", "due_date", "currency", "issuer_name", "issuer_tax_id", "receiver_name", "receiver_tax_id",
        "subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total"},
    ToRow = (row as record) =>
        let
            result = row[result],
            document = Get(result, "document"),
            header = Get(document, "header"),
            issuer = Get(document, "issuer"),
            receiver = Get(document, "receiver"),
            totals = Get(document, "totals"),
            reasons = Get(result, "reasons")
        in
            Record.FromList({
                row[document_id], row[Name],
                if result = null then "unreadable_file" else result[decision],
                if reasons = null then null
                    else Text.Combine(List.Transform(reasons, each Text.From(_)), "; "),
                Get(Get(result, "failure"), "code"), Get(document, "family"), Get(header, "number"),
                Get(header, "issue_date"), Get(header, "due_date"), Get(header, "currency"),
                Get(issuer, "name"), Get(issuer, "tax_id"), Get(receiver, "name"), Get(receiver, "tax_id"),
                Get(totals, "subtotal"), Get(totals, "discount_total"), Get(totals, "charge_total"),
                Get(totals, "tax_total"), Get(totals, "withholding_total"), Get(totals, "grand_total")
            }, Columns),
    Rows = Table.FromRecords(List.Transform(Table.ToRecords(ResultadosWarThoth), ToRow), Columns),
    TextColumns = {"document_id", "file_name", "decision", "reasons", "failure_code", "family", "number",
        "currency", "issuer_name", "issuer_tax_id", "receiver_name", "receiver_tax_id"},
    AmountColumns = {"subtotal", "discount_total", "charge_total", "tax_total", "withholding_total",
        "grand_total"},
    // "en-US" because the Engine writes a decimal point. A bad value shows as an error, never as zero.
    Typed = Table.TransformColumnTypes(Rows,
        List.Transform(TextColumns, each {_, type text})
            & {{"issue_date", type date}, {"due_date", type date}}
            & List.Transform(AmountColumns, each {_, Currency.Type}), "en-US")
in
    Typed
