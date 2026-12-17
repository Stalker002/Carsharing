using Microsoft.Maui.Handlers;
using Microsoft.Maui.Maps;
using Microsoft.UI.Xaml;
using Microsoft.UI.Xaml.Controls;
using IMap = Microsoft.Maui.Maps.IMap;

namespace CarsharingMobile.Platforms.Windows;

/// <summary>
/// Lightweight WinUI placeholder for MAUI Maps so the Windows target launches cleanly without NotImplementedException.
/// </summary>
public sealed class WindowsStubMapHandler() : ViewHandler<IMap, Microsoft.UI.Xaml.Controls.Grid>(StubMapper, StubCommandMapper)
{
    public static readonly IPropertyMapper<IMap, WindowsStubMapHandler> StubMapper =
        new PropertyMapper<IMap, WindowsStubMapHandler>(ViewMapper);

    public static readonly CommandMapper<IMap, WindowsStubMapHandler> StubCommandMapper =
        new(ViewCommandMapper)
        {
            [nameof(IMap.MoveToRegion)] = static (_, _, _) => { }
        };

    protected override Microsoft.UI.Xaml.Controls.Grid CreatePlatformView()
    {
        var grid = new Microsoft.UI.Xaml.Controls.Grid
        {
            Background = new Microsoft.UI.Xaml.Media.SolidColorBrush(global::Windows.UI.Color.FromArgb(255, 238, 244, 255))
        };

        var panel = new StackPanel
        {
            HorizontalAlignment = Microsoft.UI.Xaml.HorizontalAlignment.Center,
            VerticalAlignment = Microsoft.UI.Xaml.VerticalAlignment.Center,
            Spacing = 8,
            Padding = new Microsoft.UI.Xaml.Thickness(24)
        };

        panel.Children.Add(new TextBlock
        {
            Text = "Карта Google Maps доступна на Android / iOS",
            FontSize = 18,
            FontWeight = Microsoft.UI.Text.FontWeights.SemiBold,
            HorizontalAlignment = Microsoft.UI.Xaml.HorizontalAlignment.Center,
            TextWrapping = TextWrapping.Wrap
        });

        panel.Children.Add(new TextBlock
        {
            Text = "На Windows используйте меню (≡) → «Поездки» для управления ESP32 и телеметрии.",
            FontSize = 13,
            HorizontalAlignment = Microsoft.UI.Xaml.HorizontalAlignment.Center,
            TextWrapping = TextWrapping.Wrap
        });

        grid.Children.Add(panel);
        return grid;
    }
}

public sealed class WindowsStubMapPinHandler() : ElementHandler<IMapPin, object>(ElementMapper)
{
    protected override object CreatePlatformElement() => new();
}

public sealed class WindowsStubMapElementHandler() : ElementHandler<IMapElement, object>(ElementMapper)
{
    protected override object CreatePlatformElement() => new();
}
