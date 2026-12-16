// External Components
using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;

// Internal Components
using MealPlanner.Integrations.Abstractions;
using MealPlanner.Integrations.Weather.Models;

namespace MealPlanner.Integrations.Weather;

public class ApiKeyNotSetException(
    string message = "The weather API key is not set. Please set the key before using the weather service.")
    : Exception(message)
{ }

public class ApiKeyNotValidException(
    string message = "The weather API key is not valid. Please check the key and try again.",
    Exception? inner = null) : Exception(message, inner)
{ }

public interface IWeatherApiKeyManager
{
    Task<string> GetAccountId();
    Task<List<string>> GetAvailableLocationsAsync(CancellationToken ct = default);
    string GetApiKey();
    bool HasApiKey();
    Task SetApiKey(string apiKey);
}

public class WeatherApiKeyManager(HttpClient httpClient) : IWeatherApiKeyManager, IKeyManager
{
    private string? _apiKey;
    private string? _accountId;
    private List<string>? _cachedLocations;

    /// <summary>Stores the key and checks it by looking up the account ID. Clears it if it fails.</summary>
    /// <param name="apiKey">The weather service API key to use.</param>
    public async Task SetApiKey(string apiKey)
    {
        _apiKey = apiKey;
        _accountId = null;
        _cachedLocations = null;

        try
        {
            _ = await GetAccountId();
        }
        catch (Exception ex)
        {
            _apiKey = null;
            throw new ApiKeyNotValidException(inner: ex);
        }
    }

    /// <summary>Returns the stored key, or throws ApiKeyNotSetException if none is set.</summary>
    public string GetApiKey() => _apiKey ?? throw new ApiKeyNotSetException();

    /// <summary>Whether a key has been set.</summary>
    public bool HasApiKey() => _apiKey != null;

    /// <summary>Lists the locations the account's plan covers, sorted by name. Cached after the first call.</summary>
    /// <param name="ct">Cancels the request.</param>
    public async Task<List<string>> GetAvailableLocationsAsync(CancellationToken ct = default)
    {
        if (_apiKey == null) throw new ApiKeyNotSetException();
        if (_cachedLocations is not null) return _cachedLocations;

        // Ask for active locations only. Free plans list paid-only locations too, but those return 403 when queried,
        // so including them would make the dropdown offer locations that always fail.
        using HttpRequestMessage request = new(HttpMethod.Get, "v1/locations?status=active")
        {
            Headers = { Authorization = new AuthenticationHeaderValue("Bearer", _apiKey) },
        };
        using HttpResponseMessage response = await httpClient.SendAsync(request, ct);
        response.EnsureSuccessStatusCode();
        LocationListResponse? body = await response.Content.ReadFromJsonAsync<LocationListResponse>(ct);

        _cachedLocations = [.. (body?.Locations ?? []).Select(l => l.Name).Where(n => !string.IsNullOrWhiteSpace(n))
            .OrderBy(n => n, StringComparer.Ordinal)];

        return _cachedLocations;
    }

    /// <summary>Returns the account ID for the stored key. Cached after the first successful call.</summary>
    public async Task<string> GetAccountId()
    {
        if (_accountId != null) return _accountId;
        if (_apiKey == null) throw new ApiKeyNotSetException();

        try
        {
            using HttpRequestMessage request = new(HttpMethod.Get, "v1/account")
            {
                Headers = { Authorization = new AuthenticationHeaderValue("Bearer", _apiKey) },
            };
            using HttpResponseMessage response = await httpClient.SendAsync(request);
            if (response.StatusCode == HttpStatusCode.Unauthorized) throw new ApiKeyNotValidException();

            response.EnsureSuccessStatusCode();
            AccountResponse? account = await response.Content.ReadFromJsonAsync<AccountResponse>();
            _accountId = account?.Id;
        }
        catch (Exception ex) when (ex is not ApiKeyNotValidException)
        {
            throw new ApiKeyNotValidException(inner: ex);
        }

        return _accountId is null or "" ? throw new ApiKeyNotValidException() : _accountId;
    }

    Task<string> IKeyManager.GetAccountIdAsync(CancellationToken ct) => GetAccountId();

    async Task<IEnumerable<string>> IKeyManager.GetAvailableLocationsAsync(CancellationToken ct) =>
        await GetAvailableLocationsAsync(ct);
}
