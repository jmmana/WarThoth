namespace WarThoth.Client;

/// <summary>Any failure of a call: stable code, HTTP status, Engine stage and seconds to wait.</summary>
public class WarThothException(string code, int? status = null, string? stage = null, int? retryAfter = null)
    : Exception(status is null ? code : $"{code} (status {status})")
{
    public string Code { get; } = code;
    public int? Status { get; } = status;
    public string? Stage { get; } = stage;
    public int? RetryAfter { get; } = retryAfter;
}

/// <summary>4xx: the request or the file is not accepted.</summary>
public sealed class RequestRefusedException(string code, int? status, string? stage, int? retryAfter)
    : WarThothException(code, status, stage, retryAfter);

/// <summary>503: busy or without a model.</summary>
public sealed class ServiceUnavailableException(string code, int? status, string? stage, int? retryAfter)
    : WarThothException(code, status, stage, retryAfter);

/// <summary>No answer in time; the Engine may still be working.</summary>
public sealed class RequestTimeoutException() : WarThothException("timeout");
