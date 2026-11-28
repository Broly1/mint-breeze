# Mint Breeze

The Linux Mint KDE look, modernized for KDE Plasma 6. It comes as two global themes,
**Mint Breeze Light** and **Mint Breeze Dark**, and picking one applies everything at once:

- **Colors:** Breeze colors with green highlights, selections, focus rings and progress bars (`#30BA78`)
- **Menu icon:** the Mint KDE menu logo (gear and LM badge), redrawn as flat HiDPI vectors
- **Folders:** the **Mint Breeze** icon theme, which keeps Breeze but paints the folders Linux Mint green (`#50C16F`, the Mint-Y folder color)
- **Splash:** a green splash screen with a loading bar
- **Wallpaper:** a 3D "Linux Mint 27" wallpaper rendered in Blender after the Mint 17.3 KDE default. It has light and dark images at 3840×2160 and 3840×2400.
- **Lock screen and login screen:** the same wallpaper (the login screen is optional)

Tested on Plasma 6.6.7 (Linux Mint 27 with KDE Plasma). Made for Kubuntu 26.04 and other Plasma 6 desktops.

![Mint Breeze Light and Dark](renders/final_both.png)

## Install

You need KDE Plasma 6. Everything installs into `~/.local/share` for your user only, so no root is
needed (except for the optional login screen).

```sh
git clone git@github.com:Broly1/mint-breeze.git
cd mint-breeze/mint-breeze-green
./install.sh --apply dark
```

Then log out and back in to see the splash screen.

### Options

| Command | What it does |
|---|---|
| `./install.sh` | Installs only. Pick the theme yourself in System Settings. |
| `./install.sh --apply light` | Installs and applies Mint Breeze Light. |
| `./install.sh --apply dark` | Installs and applies Mint Breeze Dark. |
| `./install.sh --apply auto` | Light by day and dark at night, using Plasma's automatic switching. |
| `./install.sh --apply dark --reset-layout` | Also applies the theme's desktop layout (default panel). **This replaces your current panels and widgets.** |
| `./install.sh --sddm` | Also puts the wallpaper on the Breeze login screen. Asks for `sudo`. |
| `./install.sh --uninstall` | Removes everything the installer added. |

Without `--reset-layout` your panels stay as they are, and only the look and the wallpaper change.

### From System Settings

After running `./install.sh`:

1. Open **System Settings → Colors & Themes → Global Theme**.
2. Pick **Mint Breeze Light** or **Mint Breeze Dark**.
3. To get the wallpaper as well, tick **Desktop and window layout** in the dialog. Plasma applies the wallpaper
   only through the layout, and the layout replaces your panels. If you want to keep your panels, use
   `./install.sh --apply` instead.
4. **"Switch to Dark Mode at Night"** at the top of the page now switches between Mint Breeze Light and Dark.

### Just the pieces

You can also pick parts on their own in System Settings:

| Part | Where to pick it |
|---|---|
| Colors | Colors → Mint Breeze Light / Dark |
| Icons | Icons → Mint Breeze / Mint Breeze Dark |
| Splash | Splash Screen → Mint Breeze Light / Dark |
| Wallpaper | right-click the desktop → Configure Desktop and Wallpaper → MintBreezeGreen |

## What's in the repository

| Path | Contents |
|---|---|
| `mint-breeze-green/` | The installable theme: icons, color schemes, global themes, wallpaper and `install.sh`. See its [README](mint-breeze-green/README.md) for how Plasma global themes work and what each file sets. |
| `wallpapers/` | The four wallpaper images as plain PNG files, for use anywhere. |
| `source/` | How the assets are made. |
| `reference/` | The original Mint 17.3 KDE artwork, taken from the ISO for comparison: menu icon, logo, wallpaper, splash themes and panel layout. |
| `renders/` | Previews and screenshots from a test VM. The 16-bit master renders are not in git; rebuild them with `wall3d.py`. |

## Rebuilding the assets

These are only needed to change the artwork; the theme in `mint-breeze-green/` is ready to use.

**Wallpaper** (Blender 4.2 or newer; uses Cycles on the GPU):

```sh
cd source
python3 glyphs.py glyphs     # lettering outlines (then convert strokes to paths with Inkscape, see below)
for f in linux mint 27; do
  inkscape glyphs/$f.svg --actions="select-all;object-stroke-to-path;path-union;export-plain-svg;export-filename:glyphs/${f}_fill.svg;export-do"
done
blender -b --factory-startup --python wall3d.py -- light out-light.png 3840 2160 256 logo-light.svg glyphs
blender -b --factory-startup --python wall3d.py -- dark  out-dark.png  3840 2160 256 logo-dark.svg  glyphs
```

The scene is tuned for 16:10, like the 1920×1200 original, and adapts the framing to other sizes such as
3840×2400. It renders with `ONEAPI` (Intel Arc); change `compute_device_type` in `wall3d.py` for other GPUs.

**Mint Breeze icon theme**, from any Breeze version:

```sh
python3 -I source/mkmintbreeze.py /usr/share/icons source/logo-icons mint-breeze-green/icons
```

**Other scripts:**

| Script | What it does |
|---|---|
| `source/flatlogo.py`, `source/mklogo.py` | Extract the gear, badge and LM shapes from Mint's `logo_kde.svg` and write the flat green logos. |
| `source/recolor_scheme.py` | Turns the Breeze `.colors` files green. |
| `source/splashtest.qml` | Renders the splash offscreen: `QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qml splashtest.qml`. |

## License and trademarks

The theme files derive from KDE Breeze and are GPL-2.0-or-later. The Linux Mint logo and name are
trademarks of the Linux Mint project, and the files in `reference/` are Linux Mint's own artwork. This
repository is for personal use.
