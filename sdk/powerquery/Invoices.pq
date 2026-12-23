// One row per document with its header and totals. Failed or unreadable files keep a row without amounts.
let
    Get = (value as nullable record, name as text) =>
        if value = null then null else Record.FieldOrDefault(value, name),
    Columns = {"document_id", "file_name", "decision", "reasons", "failure_code", "country", "document_type", "number",
        "issue_date", "due_date", "currency", "issuer_name", "issuer_tax_id", "receiver_name", "receiver_tax_id",
        "subtotal", "discount", "charges", "tax", "withholding", "total"},
    ToRow = (row as record) =>
        let
            result = row[result],
            invoice = Get(result, "invoice"),
            issuer = Get(invoice, "issuer"),
            receiver = Get(invoice, "receiver"),
            totals = Get(invoice, "totals"),
            reasons = Get(result, "reasons")
        in
            Record.FromList({
                row[document_id], row[Name],
                if result = null then "unreadable_file" else result[decision],
                if reasons = null then null
                    else Text.Combine(List.Transform(reasons, each _[code]), "; "),
                Get(Get(result, "failure"), "code"), Get(invoice, "country"),
                Get(invoice, "document_type"), Get(invoice, "number"),
                Get(invoice, "issue_date"), Get(invoice, "due_date"), Get(invoice, "currency"),
                Get(issuer, "name"), Get(issuer, "tax_id"), Get(receiver, "name"), Get(receiver, "tax_id"),
                Get(totals, "subtotal"), Get(totals, "discount"), Get(totals, "charges"),
                Get(totals, "tax"), Get(totals, "withholding"), Get(totals, "total")
            }, Columns),
    Rows = Table.FromRecords(List.Transform(Table.ToRecords(ResultadosWarThoth), ToRow), Columns),
    TextColumns = {"document_id", "file_name", "decision", "reasons", "failure_code", "country", "document_type", "number",
        "currency", "issuer_name", "issuer_tax_id", "receiver_name", "receiver_tax_id"},
    AmountColumns = {"subtotal", "discount", "charges", "tax", "withholding",
        "total"},
    // "en-US" because the Engine writes a decimal point. A bad value shows as an error, never as zero.
    Typed = Table.TransformColumnTypes(Rows,
        List.Transform(TextColumns, each {_, type text})
            & {{"issue_date", type date}, {"due_date", type date}}
            & List.Transform(AmountColumns, each {_, Currency.Type}), "en-US")
in
    Typed
