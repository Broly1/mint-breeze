/*
    Mint Breeze Green splash screen for Plasma 6.
    Based on the Breeze splash by Marco Martin (GPL-2.0-or-later).
*/
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    property int stage
    readonly property color accent: "#30BA78"

    gradient: Gradient {
        GradientStop { position: 0.0; color: "#232629" }
        GradientStop { position: 1.0; color: "#141618" }
    }

    onStageChanged: {
        if (stage == 2) {
            introAnimation.running = true;
        } else if (stage == 5) {
            outroAnimation.running = true;
        }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Image {
            id: logo
            readonly property real size: Kirigami.Units.gridUnit * 9
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -Kirigami.Units.gridUnit * 2
            asynchronous: true
            source: "images/logo.svg"
            sourceSize.width: size
            sourceSize.height: size
        }

        Text {
            id: title
            anchors.top: logo.bottom
            anchors.topMargin: Kirigami.Units.gridUnit * 1.5
            anchors.horizontalCenter: parent.horizontalCenter
            color: "#eff0f1"
            font.pixelSize: Kirigami.Units.gridUnit * 1.4
            font.weight: Font.Light
            font.letterSpacing: Kirigami.Units.gridUnit * 0.1
            text: "Linux Mint  <font color=\"" + root.accent + "\">KDE</font>"
            textFormat: Text.StyledText
        }

        // Slim green loading bar, filled by Plasma's startup stages (1..6)
        Rectangle {
            id: track
            anchors.top: title.bottom
            anchors.topMargin: Kirigami.Units.gridUnit * 2
            anchors.horizontalCenter: parent.horizontalCenter
            width: Kirigami.Units.gridUnit * 14
            height: Math.max(3, Kirigami.Units.gridUnit * 0.22)
            radius: height / 2
            color: Qt.rgba(1, 1, 1, 0.10)

            Rectangle {
                id: fill
                anchors { left: parent.left; top: parent.top; bottom: parent.bottom }
                radius: parent.radius
                clip: true
                width: parent.width * Math.min(1, Math.max(0.06, root.stage / 6))
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: "#24a065" }
                    GradientStop { position: 1.0; color: "#3fd08c" }
                }
                // soft moving highlight so the bar looks alive between stages
                Rectangle {
                    id: shine
                    height: parent.height
                    width: track.width * 0.18
                    radius: parent.radius
                    x: -width
                    opacity: 0.55
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0.0; color: "transparent" }
                        GradientStop { position: 0.5; color: "#b9f5d8" }
                        GradientStop { position: 1.0; color: "transparent" }
                    }
                    NumberAnimation on x {
                        from: -shine.width
                        to: fill.width
                        duration: 1600
                        loops: Animation.Infinite
                        running: Kirigami.Units.longDuration > 1
                    }
                }
                Behavior on width {
                    NumberAnimation { duration: Kirigami.Units.longDuration * 3; easing.type: Easing.OutCubic }
                }
            }

        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }
    OpacityAnimator {
        id: outroAnimation
        running: false
        target: content
        from: 1
        to: 0
        duration: Kirigami.Units.veryLongDuration
        easing.type: Easing.InOutQuad
    }
}
