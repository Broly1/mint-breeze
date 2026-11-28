# Mint Breeze

Two Plasma 6 global themes, **Mint Breeze Light** and **Mint Breeze Dark** (tested on Plasma 6.6.7
on Linux Mint 27; made for Kubuntu 26.04), that bring the Linux Mint KDE edition's look into today's
Breeze. Picking one applies everything at once: green colours and highlights (#30BA78), the Mint
menu logo, Mint-green folders (#50C16F), the green splash and the 3D "Linux Mint 27" wallpaper.

## What's inside

| Part | What it does |
|---|---|
| `icons/MintBreeze`, `icons/MintBreeze-Dark` | **Mint Breeze** icon theme: inherits Breeze / Breeze Dark, with every coloured folder (32 px and up, `folder-*`, `user-home`, `inode-directory` …) painted Linux Mint green (`#50C16F`, the Mint-Y folder colour) so it stays green whatever accent colour you choose, plus a flat HiDPI redraw of Mint KDE's menu logo (`start-here-kde`, `distributor-logo` …). The small 16–24 px folders stay Breeze's monochrome outlines. |
| `color-schemes/MintBreezeGreen{Light,Dark}.colors` | Breeze Light/Dark with every blue moved to green: selection, focus rings, progress bars, sliders, links, hover. The folders are coloured by the icon theme, not by these schemes. |
| `look-and-feel/org.mintbreezegreen.{light,dark}.desktop` | The two global themes. `contents/defaults` sets the colour scheme, icons, Breeze style, Plasma style, cursor, window decoration, window switcher and splash. `contents/layouts/org.kde.plasma.desktop-layout.js` sets the default panel and the wallpaper. `contents/splash` holds the splash with the new logo and a green loading bar driven by Plasma's startup stages. |
| `wallpapers/MintBreezeGreen` | 3D "Linux Mint 27" wallpaper rendered in Blender (`source/wall3d.py`), matched against the Mint 17.3 KDE default: framing, soft key light from the right, brushed-aluminium "Linux" and version medallion, polished chrome gear. Light and dark images at 3840×2160 (16:9) and 3840×2400 (16:10); Plasma picks the size for the screen and the image for the colour scheme. |

## Install

    ./install.sh --apply dark                  # or light; no arguments installs only
    ./install.sh --apply auto                  # light by day, dark at night
    ./install.sh --apply dark --reset-layout   # also replace panels with the theme's default panel
    ./install.sh --sddm                        # also put the wallpaper on the login screen (sudo)
    ./install.sh --uninstall

Everything except `--sddm` goes into `~/.local/share` and needs no root. Log out and back in to see the splash.

Or pick **Mint Breeze Light/Dark** in System Settings > Colors & Themes > Global Theme.

## How Plasma global themes work (and what the installer adds)

A global theme only changes what its package carries:

- **`contents/defaults`** covers the colour scheme, icon theme, application and Plasma style, cursor,
  window decoration, window switcher and splash. Plasma writes these to `~/.config/kdedefaults/`.
  It ignores an `AccentColor` key there.
- **The wallpaper and panels come only from `contents/layouts/…-layout.js`.** Plasma runs that script
  only when "Desktop and window layout" is ticked while applying, or with `plasma-apply-lookandfeel
  --resetLayout`, and it replaces the current panels. Without it, `install.sh --apply` sets the
  wallpaper directly and keeps your panels.
- **The installer sets what a global theme can't:**
  - the light/dark pair (`kdeglobals [KDE] DefaultLightLookAndFeel/DefaultDarkLookAndFeel`), which
    makes "Switch to Dark Mode at Night" in System Settings flip between Mint Breeze Light and Dark;
  - the lock screen wallpaper (`kscreenlockerrc`);
  - on `--apply`, removes any custom or wallpaper-derived accent colour that would override the green;
  - with `--sddm`, the login screen wallpaper.

## Notes

- The Linux Mint logo and name are trademarks of the Linux Mint project. This theme is for personal
  use; rename it and drop the logo before publishing it anywhere (for example on the KDE Store).
- The splash is based on the Breeze splash (GPL-2.0-or-later); the colour schemes derive from Breeze.
