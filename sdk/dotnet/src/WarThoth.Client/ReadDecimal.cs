using System.Globalization;
using System.Text.Json;

namespace WarThoth.Client;

/// <summary>Exact reading of amounts.</summary>
public static class DecimalReading
{
    /// <summary>Turn a decimal string of a result into decimal; null stays null and JSON numbers are refused.</summary>
    public static decimal? ReadDecimal(this JsonElement value) => value.ValueKind == JsonValueKind.Null
        ? null
        : decimal.Parse(value.GetString()!, NumberStyles.AllowLeadingSign | NumberStyles.AllowDecimalPoint,
            CultureInfo.InvariantCulture);
}
