using System.Text.Json;

namespace WarThoth.Client;

public sealed partial class WarThothClient
{
    /// <summary>POST /v1/extractions: send one invoice file, with its two-letter country if known; amounts stay decimal strings.</summary>
    public async Task<JsonElement> ExtractDocumentAsync(string path, string? country = null,
        CancellationToken cancellationToken = default)
    {
        var data = await File.ReadAllBytesAsync(path, cancellationToken).ConfigureAwait(false);
        // The Engine ignores the file name, so the real one is never sent.
        var form = new MultipartFormDataContent { { new ByteArrayContent(data), "\"file\"", "\"upload\"" } };
        if (!string.IsNullOrEmpty(country))
        {
            var field = new StringContent(country);
            field.Headers.ContentType = null;
            form.Add(field, "\"country\"");
        }
        using var request = new HttpRequestMessage(HttpMethod.Post, "/v1/extractions") { Content = form };
        // Lets the Engine refuse a large file before it is sent, so its 413 is not lost.
        request.Headers.ExpectContinue = true;
        return await SendApiRequest(request, TimeSpan.FromSeconds(300), cancellationToken).ConfigureAwait(false);
    }
}
