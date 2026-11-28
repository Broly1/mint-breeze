// Mint Breeze desktop layout: Plasma's default panel (the Kickoff button shows the green Mint logo
// from the Mint Breeze icon theme) and the 3D "Linux Mint 27" wallpaper on every desktop.
// Plasma runs this only when "Desktop and window layout" is ticked while applying the global theme,
// or with `plasma-apply-lookandfeel --resetLayout`.
loadTemplate("org.kde.plasma.desktop.defaultPanel")

// One wallpaper package holds a light and a dark image; Plasma picks the one matching the colour scheme.
var wallpaper = "file://" + userDataPath("wallpapers", "MintBreezeGreen")

var desktopsArray = desktopsForActivity(currentActivity())
for (var j = 0; j < desktopsArray.length; j++) {
    var desktop = desktopsArray[j]
    desktop.wallpaperPlugin = "org.kde.image"
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"]
    desktop.writeConfig("Image", wallpaper)
    desktop.writeConfig("FillMode", 2)          // scaled and cropped
}
