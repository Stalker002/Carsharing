using System.Diagnostics;
using System.Net.Http.Json;

namespace CarsharingMobile.Services;

public sealed record TelematicsDeviceDto(
    Guid Id,
    Guid? CarId,
    string? Name,
    string Protocol,
    string Status,
    DateTimeOffset? LastSeenAtUtc);

public sealed record TelematicsDeviceStateDto(
    Guid DeviceId,
    Guid? CarId,
    bool IsOnline,
    DateTimeOffset? LastSeenAtUtc,
    double? LastLatitude,
    double? LastLongitude,
    decimal? LastSpeedKmh,
    bool GpsFix);

public sealed record TelematicsPacketDto(
    Guid Id,
    Guid DeviceId,
    Guid? CarId,
    DateTimeOffset? DeviceTimestampUtc,
    DateTimeOffset ReceivedAtUtc,
    double? Latitude,
    double? Longitude,
    decimal? GpsSpeedKmh,
    bool GpsFix,
    int? Satellites,
    int? GsmSignalLevel,
    decimal? BatteryVoltage,
    decimal? FuelLevelPercent,
    decimal? OdometerKm,
    decimal? CanSpeedKmh,
    bool? IgnitionOn);

public sealed record TelematicsPagedPacketsDto(
    List<TelematicsPacketDto> Items,
    int Page,
    int PageSize,
    int TotalCount);

public sealed record TelematicsCommandResponseDto(
    Guid Id,
    string Type,
    string Status,
    DateTimeOffset CreatedAtUtc,
    DateTimeOffset? ExpiresAtUtc);

public sealed class TelematicsService(HttpClient httpClient)
{
    public async Task<List<TelematicsDeviceDto>> GetDevicesAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            var devices = await httpClient.GetFromJsonAsync<List<TelematicsDeviceDto>>(
                "api/telematics/devices",
                cancellationToken);
            return devices ?? [];
        }
        catch (Exception ex)
        {
            Debug.WriteLine($"TelematicsService.GetDevicesAsync error: {ex.Message}");
            return [];
        }
    }

    public async Task<TelematicsDeviceStateDto?> GetDeviceStateAsync(Guid deviceId, CancellationToken cancellationToken = default)
    {
        try
        {
            return await httpClient.GetFromJsonAsync<TelematicsDeviceStateDto>(
                $"api/telematics/devices/{deviceId}/state",
                cancellationToken);
        }
        catch (Exception ex)
        {
            Debug.WriteLine($"TelematicsService.GetDeviceStateAsync error: {ex.Message}");
            return null;
        }
    }

    public async Task<TelematicsPacketDto?> GetLatestPacketAsync(Guid deviceId, CancellationToken cancellationToken = default)
    {
        try
        {
            var paged = await httpClient.GetFromJsonAsync<TelematicsPagedPacketsDto>(
                $"api/telematics/devices/{deviceId}/packets?page=1&pageSize=1",
                cancellationToken);
            return paged?.Items.FirstOrDefault();
        }
        catch (Exception ex)
        {
            Debug.WriteLine($"TelematicsService.GetLatestPacketAsync error: {ex.Message}");
            return null;
        }
    }

    public async Task<(TelematicsCommandResponseDto? Command, string? Error)> SendCommandAsync(
        Guid deviceId,
        string commandType,
        object? payload = null,
        CancellationToken cancellationToken = default)
    {
        try
        {
            var response = await httpClient.PostAsJsonAsync(
                $"api/telematics/devices/{deviceId}/commands",
                new
                {
                    type = commandType,
                    payload = payload ?? new { }
                },
                cancellationToken);

            if (response.IsSuccessStatusCode)
            {
                var created = await response.Content.ReadFromJsonAsync<TelematicsCommandResponseDto>(cancellationToken);
                return (created, null);
            }

            var error = await response.Content.ReadAsStringAsync(cancellationToken);
            return (null, string.IsNullOrWhiteSpace(error) ? response.StatusCode.ToString() : error);
        }
        catch (Exception ex)
        {
            Debug.WriteLine($"TelematicsService.SendCommandAsync error: {ex.Message}");
            return (null, ex.Message);
        }
    }
}
