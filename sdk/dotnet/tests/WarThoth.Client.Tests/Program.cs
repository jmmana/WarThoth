// The shared vectors against the fake server: dotnet run --project tests/WarThoth.Client.Tests
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using WarThoth.Client;

static string FindVectors([CallerFilePath] string source = "") =>
    Path.GetFullPath(Path.Combine(Path.GetDirectoryName(source)!, "../../../vectors"));

static void Check(bool condition, string what)
{
    if (!condition) throw new Exception($"failed: {what}");
}

var vectors = FindVectors();
var cases = JsonNode.Parse(File.ReadAllText(Path.Combine(vectors, "cases.json")))!.AsArray();
var start = new ProcessStartInfo("python3") { RedirectStandardOutput = true };
start.ArgumentList.Add(Path.Combine(vectors, "run_fake_server.py"));
using var server = Process.Start(start)!;
try
{
    var port = int.Parse((await server.StandardOutput.ReadLineAsync())!);
    foreach (var item in cases)
    {
        var name = item!["name"]!.GetValue<string>();
        using var client = new WarThothClient(item["token"]!.GetValue<string>(), port,
            TimeSpan.FromSeconds(item["timeout_seconds"]!.GetValue<double>()));
        var expected = item["expected_error"];
        try
        {
            var result = item["operation"]!.GetValue<string>() == "health"
                ? await client.CheckHealthAsync()
                : await client.ExtractDocumentAsync(Path.Combine(vectors, "sample.xml"), item["country"]?.GetValue<string>());
            Check(expected is null, $"{name}: no error raised");
            Check(JsonNode.DeepEquals(JsonNode.Parse(result.GetRawText()), item["expected_result"]), name);
        }
        catch (WarThothException error) when (expected is not null)
        {
            var type = expected["type"]!.GetValue<string>() switch
            {
                "request_refused" => typeof(RequestRefusedException),
                "service_unavailable" => typeof(ServiceUnavailableException),
                "timeout" => typeof(RequestTimeoutException),
                _ => typeof(WarThothException),
            };
            Check(error.GetType() == type && error.Code == expected["code"]!.GetValue<string>()
                && error.Status == expected["status"]?.GetValue<int>()
                && error.Stage == expected["stage"]?.GetValue<string>()
                && error.RetryAfter == expected["retry_after"]?.GetValue<int>(), $"{name}: {error.GetType().Name} {error.Message}");
        }
        Console.WriteLine($"ok {name}");
    }
    using var http = new HttpClient();
    var counts = JsonNode.Parse(await http.GetStringAsync($"http://127.0.0.1:{port}/_counts"))!.AsObject();
    Check(counts.Count == cases.Count && counts.All(entry => entry.Value!.GetValue<int>() == 1), "one request each");

    var home = Directory.CreateTempSubdirectory("warthoth-");
    Environment.SetEnvironmentVariable("HOME", home.FullName);
    using var fromFile = new WarThothClient(port: port);
    try
    {
        await fromFile.CheckHealthAsync();
        Check(false, "missing token");
    }
    catch (WarThothException error)
    {
        Check(error.Code == "token_not_found", error.Code);
    }
    Directory.CreateDirectory(Path.Combine(home.FullName, ".warthoth"));
    File.WriteAllText(Path.Combine(home.FullName, ".warthoth", "api-token"), cases[0]!["token"]!.GetValue<string>() + "\n");
    Check((await fromFile.CheckHealthAsync()).GetProperty("status").GetString() == "ok", "token file");
    home.Delete(true);
    using var amount = JsonDocument.Parse("\"12345678901234567.89\"");
    Check(amount.RootElement.ReadDecimal() == 12345678901234567.89m, "decimal");
    Console.WriteLine($"all {cases.Count} vectors passed");
}
finally
{
    server.Kill();
}
