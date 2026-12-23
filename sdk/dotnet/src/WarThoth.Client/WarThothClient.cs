namespace WarThoth.Client;

/// <summary>Client of the local Engine API on 127.0.0.1; no retry, redirect or proxy.</summary>
public sealed partial class WarThothClient : IDisposable
{
    private readonly HttpClient _http;
    private readonly string? _token;
    private readonly TimeSpan? _timeout;

    /// <summary>Token defaults to ~/.warthoth/api-token; timeout defaults to 5 s for health and 300 s to extract.</summary>
    public WarThothClient(string? token = null, int port = 8765, TimeSpan? timeout = null)
    {
        (_token, _timeout) = (token, timeout);
        _http = new HttpClient(new SocketsHttpHandler { AllowAutoRedirect = false, UseProxy = false })
        {
            BaseAddress = new Uri($"http://127.0.0.1:{port}"),
            Timeout = System.Threading.Timeout.InfiniteTimeSpan,
        };
    }

    public void Dispose() => _http.Dispose();
}
