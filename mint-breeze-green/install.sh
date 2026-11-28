#!/bin/sh
# Install Mint Breeze (light + dark Plasma 6 global themes) for the current user.
#
#   ./install.sh                      install only; pick it in System Settings > Colors & Themes > Global Theme
#   ./install.sh --apply dark         install and apply (light | dark | auto)
#   ./install.sh --apply auto         follow Plasma's day/night light/dark switching with the Mint Breeze pair
#   ./install.sh --apply dark --reset-layout
#                                     also apply the theme's desktop layout (default panel); this replaces
#                                     your current panels and widgets, like ticking "Desktop and window layout"
#   ./install.sh --sddm               also put the wallpaper on the Breeze login screen (asks for sudo)
#   ./install.sh --uninstall
set -e
here=$(cd "$(dirname "$0")" && pwd)
data=${XDG_DATA_HOME:-$HOME/.local/share}
LIGHT=org.mintbreezegreen.light.desktop
DARK=org.mintbreezegreen.dark.desktop
wallpaper="$data/wallpapers/MintBreezeGreen"
kw=$(command -v kwriteconfig6 || command -v kwriteconfig5 || true)
kr=$(command -v kreadconfig6 || command -v kreadconfig5 || true)

apply= reset= sddm= uninstall=
while [ $# -gt 0 ]; do
    case "$1" in
        --apply) apply=${2:-dark}; shift ;;
        --reset-layout) reset=1 ;;
        --sddm) sddm=1 ;;
        --uninstall) uninstall=1 ;;
        -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
    shift
done
case "$apply" in ''|light|dark|auto) ;; *) echo "--apply takes light, dark or auto" >&2; exit 2 ;; esac

if [ -n "$uninstall" ]; then
    rm -rf "$data/icons/MintBreeze" "$data/icons/MintBreeze-Dark" \
           "$data/icons/MintBreezeGreen" "$data/icons/MintBreezeGreen-Dark" \
           "$data/color-schemes/MintBreezeGreenLight.colors" "$data/color-schemes/MintBreezeGreenDark.colors" \
           "$data/plasma/look-and-feel/$LIGHT" "$data/plasma/look-and-feel/$DARK" \
           "$wallpaper"
    if [ -n "$kw" ] && [ -n "$kr" ]; then
        [ "$($kr --file kdeglobals --group KDE --key DefaultLightLookAndFeel)" = "$LIGHT" ] && \
            $kw --file kdeglobals --group KDE --key DefaultLightLookAndFeel --delete
        [ "$($kr --file kdeglobals --group KDE --key DefaultDarkLookAndFeel)" = "$DARK" ] && \
            $kw --file kdeglobals --group KDE --key DefaultDarkLookAndFeel --delete
    fi
    echo "Removed. Pick another Global Theme in System Settings if Mint Breeze was active."
    exit 0
fi

# ---------------------------------------------------------------- files
rm -rf "$data/icons/MintBreezeGreen" "$data/icons/MintBreezeGreen-Dark"   # old name, replaced by Mint Breeze
mkdir -p "$data/icons" "$data/color-schemes" "$data/plasma/look-and-feel" "$data/wallpapers"
cp -a "$here/icons/." "$data/icons/"
cp -a "$here/color-schemes/." "$data/color-schemes/"
cp -a "$here/look-and-feel/." "$data/plasma/look-and-feel/"
cp -a "$here/wallpapers/." "$data/wallpapers/"
command -v gtk-update-icon-cache >/dev/null 2>&1 && {
    gtk-update-icon-cache -q -f "$data/icons/MintBreeze" 2>/dev/null || true
    gtk-update-icon-cache -q -f "$data/icons/MintBreeze-Dark" 2>/dev/null || true
}
echo "Installed to $data"

# ---------------------------------------------------------------- the parts a global theme cannot set
if [ -n "$kw" ]; then
    # the light/dark pair Plasma switches between (System Settings > Global Theme > light/dark)
    $kw --file kdeglobals --group KDE --key DefaultLightLookAndFeel "$LIGHT"
    $kw --file kdeglobals --group KDE --key DefaultDarkLookAndFeel "$DARK"
    # lock screen wallpaper
    $kw --file kscreenlockerrc --group Greeter --key WallpaperPlugin org.kde.image
    $kw --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General \
        --key Image "file://$wallpaper"
    echo "Set Mint Breeze as the light/dark theme pair and as the lock screen wallpaper."
fi

if [ -n "$sddm" ]; then
    # SDDM runs as its own user, so the image must live outside $HOME
    sudo mkdir -p /usr/share/wallpapers/MintBreezeGreen /etc/sddm.conf.d
    sudo cp -a "$here/wallpapers/MintBreezeGreen/." /usr/share/wallpapers/MintBreezeGreen/
    printf '[General]\nbackground=/usr/share/wallpapers/MintBreezeGreen/contents/images_dark/3840x2160.png\n' |
        sudo tee /usr/share/sddm/themes/breeze/theme.conf.user >/dev/null
    printf '[Theme]\nCurrent=breeze\n' | sudo tee /etc/sddm.conf.d/zz-mint-breeze.conf >/dev/null
    echo "Login screen: Breeze with the Mint Breeze wallpaper."
fi

# ---------------------------------------------------------------- apply
[ -z "$apply" ] && {
    echo "Apply it in System Settings > Colors & Themes > Global Theme > Mint Breeze Light / Dark."
    echo "Tick \"Desktop and window layout\" there to get the wallpaper and default panel too."
    exit 0
}
theme=$DARK
[ "$apply" = light ] && theme=$LIGHT
if [ "$apply" = auto ]; then
    hour=$(date +%H)
    [ "$hour" -ge 7 ] && [ "$hour" -lt 19 ] && theme=$LIGHT
fi
if [ -n "$kw" ]; then
    # a custom or wallpaper-derived accent colour would override the green highlights of the scheme
    $kw --file kdeglobals --group General --key AccentColor --delete
    $kw --file kdeglobals --group General --key accentColorFromWallpaper false
fi
if [ -n "$reset" ]; then
    plasma-apply-lookandfeel -a "$theme" --resetLayout
else
    plasma-apply-lookandfeel -a "$theme"
    # the global theme sets the wallpaper only through its layout; keep the panels and set it directly
    plasma-apply-wallpaperimage "$wallpaper" >/dev/null 2>&1 || true
fi
[ "$apply" = auto ] && [ -n "$kw" ] && $kw --file kdeglobals --group KDE --key AutomaticLookAndFeel true
echo "Applied $theme${reset:+ with its desktop layout}. Log out and back in to see the new splash screen."
[ "$apply" = auto ] && echo "Plasma now switches between Mint Breeze Light and Dark with day and night."
exit 0
