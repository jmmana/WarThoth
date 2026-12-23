namespace WarThoth.Client;

public sealed partial class WarThothClient
{
    /// <summary>Return the given token, or the one saved in ~/.warthoth/api-token.</summary>
    private static string ReadApiToken(string? token)
    {
        if (token is null)
        {
            try
            {
                var home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile,
                    Environment.SpecialFolderOption.DoNotVerify);
                token = File.ReadAllText(Path.Combine(home, ".warthoth", "api-token"));
            }
            catch (Exception error) when (error is IOException or UnauthorizedAccessException)
            {
                throw new WarThothException("token_not_found");
            }
        }
        token = token.Trim();
        return token.Length > 0 && token.All(character => character is >= '!' and <= '~')
            ? token
            : throw new WarThothException("token_invalid");
    }
}
