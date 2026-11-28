import QtQuick
import QtQuick.Window
Window {
    id: win; width: 1920; height: 1080; visible: true
    Loader { id: ld; anchors.fill: parent; source: "file:///run/media/wd-blue/mint-theme/mint-breeze-green/look-and-feel/org.mintbreezegreen.dark.desktop/contents/splash/Splash.qml" }
    Timer { interval: 100; running: true; onTriggered: ld.item.stage = 2 }
    Timer { interval: 600; running: true; onTriggered: ld.item.stage = 4 }
    Timer { interval: 3500; running: true; onTriggered: win.contentItem.grabToImage(function(r){ r.saveToFile("/run/media/wd-blue/mint-theme/renders/splash_test.png"); Qt.quit() }) }
}
