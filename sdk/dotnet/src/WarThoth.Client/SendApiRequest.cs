using System.Net.Http.Headers;
using System.Text.Json;

namespace WarThoth.Client;

public sealed partial class WarThothClient
{
    /// <summary>Send once and return the JSON object or throw.</summary>
    private async Task<JsonElement> SendApiRequest(HttpRequestMessage request, TimeSpan timeout,
        CancellationToken cancellationToken)
    {
        request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", ReadApiToken(_token));
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        deadline.CancelAfter(_timeout ?? timeout);
        int status;
        int? retryAfter;
        byte[] data;
        try
        {
            using var response = await _http.SendAsync(request, deadline.Token).ConfigureAwait(false);
            status = (int)response.StatusCode;
            retryAfter = (int?)response.Headers.RetryAfter?.Delta?.TotalSeconds;
            data = await response.Content.ReadAsByteArrayAsync(deadline.Token).ConfigureAwait(false);
        }
        catch (OperationCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            throw new RequestTimeoutException();
        }
        catch (Exception error) when (error is HttpRequestException or IOException)
        {
            throw new WarThothException("connection_failed");
        }
        JsonElement answer = default;
        try
        {
            using var parsed = JsonDocument.Parse(data);
            answer = parsed.RootElement.Clone();
        }
        catch (JsonException)
        {
            // Reported below by status.
        }
        var isObject = answer.ValueKind == JsonValueKind.Object;
        if (status == 200 && isObject) return answer;
        string? code = null, stage = null;
        if (isObject && answer.TryGetProperty("error", out var details) && details.ValueKind == JsonValueKind.Object)
        {
            code = details.TryGetProperty("code", out var codeValue) ? codeValue.GetString() : null;
            stage = details.TryGetProperty("stage", out var stageValue) ? stageValue.GetString() : null;
        }
        code ??= status == 200 ? "invalid_response" : "unexpected_status";
        throw status == 503 ? new ServiceUnavailableException(code, status, stage, retryAfter)
            : status is >= 400 and < 500 ? new RequestRefusedException(code, status, stage, retryAfter)
            : new WarThothException(code, status, stage, retryAfter);
    }
}
