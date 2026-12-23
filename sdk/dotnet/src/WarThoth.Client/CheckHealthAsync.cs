using System.Text.Json;

namespace WarThoth.Client;

public sealed partial class WarThothClient
{
    /// <summary>GET /v1/health: status, engine_version and has_reader of the running Engine.</summary>
    public async Task<JsonElement> CheckHealthAsync(CancellationToken cancellationToken = default)
    {
        using var request = new HttpRequestMessage(HttpMethod.Get, "/v1/health");
        return await SendApiRequest(request, TimeSpan.FromSeconds(5), cancellationToken).ConfigureAwait(false);
    }
}
