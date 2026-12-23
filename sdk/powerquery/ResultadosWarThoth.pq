// One row per document. The same content found twice is kept once (newest file), so totals never repeat.
let
    ReadResult = (content as binary) =>
        let
            parsed = try Json.Document(content, 65001),
            isResult = not parsed[HasError] and Value.Is(parsed[Value], type record)
                and Record.HasFields(parsed[Value], {"decision", "metadata"})
        in
            if isResult then parsed[Value] else null,
    Files = Table.SelectRows(Folder.Files(CarpetaResultados),
        each Text.Lower([Extension]) = ".json" and [Name] <> "batch-report.json"),
    Parsed = Table.AddColumn(Files, "result", each ReadResult([Content])),
    Identified = Table.AddColumn(Parsed, "document_id", each
        let
            digest = if [result] = null then null else Record.FieldOrDefault([result][metadata], "input_sha256")
        in
            if digest = null then [Folder Path] & [Name] else digest, type text),
    // Buffer keeps the sort order, which Table.Distinct would otherwise not promise.
    Newest = Table.Buffer(Table.Sort(Identified, {{"Date modified", Order.Descending}})),
    Unique = Table.Distinct(Newest, {"document_id"}),
    Kept = Table.SelectColumns(Unique, {"document_id", "Name", "result"})
in
    Kept
