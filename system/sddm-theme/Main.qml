import QtQuick

Rectangle {
    id: root
    width: 1920; height: 1200
    color: config.base
    property int session: Math.max(0, sessionModel.lastIndex)
    property string firstUser: ""
    property string message: ""
    property bool busy: false

    // themes can name another font file in this folder; pixel fonts need sizes in steps of 16
    readonly property bool pixel: !!config.font
    function px(n) { return pixel ? Math.max(16, Math.round(n / 16) * 16) : n }
    FontLoader { id: icons; source: "JetBrainsMonoNerdFont-Regular.ttf" }
    FontLoader { id: regular; source: root.pixel ? config.font : "JetBrainsMonoNerdFont-Regular.ttf" }
    FontLoader { source: "JetBrainsMonoNerdFont-Bold.ttf" }
    component Label: Text { color: config.text; font.family: regular.name; font.pixelSize: root.px(15) }

    function login() {
        if (busy) return
        busy = true; message = ""
        sddm.login(user.text, pass.text, session)
    }
    Connections {
        target: sddm
        function onLoginFailed() { root.busy = false; root.message = "Wrong password, try again"; pass.text = ""; pass.forceActiveFocus(); shake.restart() }
        function onLoginSucceeded() { fade.start() }
    }
    Repeater { model: userModel; Item { Component.onCompleted: if (index === 0) root.firstUser = model.name } }

    Image { anchors.fill: parent; source: config.background; fillMode: Image.PreserveAspectCrop }

    // glass card: a window onto the blurred copy of the wallpaper
    Item {
        id: card
        property real homeX: root.width * 0.07
        x: homeX; width: 420; height: content.height + 72
        anchors.verticalCenter: parent.verticalCenter
        clip: true
        Image { x: -card.x; y: -card.y; width: root.width; height: root.height; source: config.blurred; fillMode: Image.PreserveAspectCrop }
        Rectangle { anchors.fill: parent; color: config.base; opacity: 0.55 }
        Rectangle { anchors.fill: parent; color: "transparent"; border.width: 1; border.color: Qt.alpha(config.text, 0.25) }

        Column {
            id: content
            anchors.centerIn: parent
            width: parent.width - 72
            spacing: 14
            Label { id: clock; font.pixelSize: root.px(84); font.bold: !root.pixel; anchors.horizontalCenter: parent.horizontalCenter }
            Label { id: date; color: config.dim; anchors.horizontalCenter: parent.horizontalCenter }
            Item { width: 1; height: 14 }

            component Field: Rectangle {
                property alias input: ti
                property alias text: ti.text
                property string hint
                property string icon
                width: parent.width; height: 46
                color: Qt.alpha(config.base, 0.55)
                border.width: 1; border.color: ti.activeFocus ? config.accent : Qt.alpha(config.text, 0.2)
                Label { x: 14; anchors.verticalCenter: parent.verticalCenter; text: parent.icon; color: config.dim; font.family: icons.name; font.pixelSize: 17 }
                Label { x: 44; anchors.verticalCenter: parent.verticalCenter; text: parent.hint; color: config.dim; opacity: 0.7; visible: ti.text === "" }
                TextInput {
                    id: ti
                    anchors { left: parent.left; right: parent.right; leftMargin: 44; rightMargin: 14; verticalCenter: parent.verticalCenter }
                    color: config.text; selectionColor: config.accent; selectedTextColor: config.accentText
                    font.family: regular.name; font.pixelSize: root.px(15); clip: true; selectByMouse: true
                }
            }
            Field {
                id: user; icon: "\uf007"; hint: "username"
                text: userModel.lastUser || root.firstUser
                input.KeyNavigation.tab: pass.input
                input.onAccepted: pass.input.forceActiveFocus()
            }
            Field {
                id: pass; icon: "\uf023"; hint: "password"
                function forceActiveFocus() { input.forceActiveFocus() }
                input.echoMode: TextInput.Password; input.passwordCharacter: "\u2022"
                input.KeyNavigation.tab: user.input
                input.onAccepted: root.login()
            }
            Rectangle {
                width: parent.width; height: 46
                color: config.accent; opacity: root.busy ? 0.6 : go.containsMouse ? 0.85 : 1
                Label { anchors.centerIn: parent; text: root.busy ? "Logging in..." : "Log in"; color: config.accentText; font.bold: !root.pixel }
                MouseArea { id: go; anchors.fill: parent; hoverEnabled: true; onClicked: root.login() }
            }
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                height: 20; font.pixelSize: root.px(13)
                text: root.message || (keyboard.capsLock ? "Caps Lock is on" : "")
                color: config.error
            }
            // click to change session
            Item {
                width: parent.width; height: 20
                Repeater {
                    model: sessionModel
                    Label { visible: index === root.session; anchors.centerIn: parent; font.pixelSize: root.px(13); color: config.dim
                            text: (root.pixel ? "" : "\uf108  ") + model.name + (sessionModel.rowCount() > 1 ? (root.pixel ? " >" : "  \uf0dc") : "") }
                }
                MouseArea { anchors.fill: parent; onClicked: root.session = (root.session + 1) % Math.max(1, sessionModel.rowCount()) }
            }
        }
    }
    SequentialAnimation {
        id: shake; loops: 2
        NumberAnimation { target: card; property: "x"; to: card.homeX - 10; duration: 50 }
        NumberAnimation { target: card; property: "x"; to: card.homeX + 10; duration: 50 }
        NumberAnimation { target: card; property: "x"; to: card.homeX; duration: 50 }
    }

    Row {
        anchors { right: parent.right; bottom: parent.bottom; margins: 32 }
        spacing: 10
        component Power: Rectangle {
            property string icon
            property string label
            signal pressed()
            width: row.width + 32; height: 40
            color: area.containsMouse ? config.accent : Qt.alpha(config.base, 0.7)
            border.width: 1; border.color: Qt.alpha(config.text, 0.2)
            Row { id: row; anchors.centerIn: parent; spacing: 10
                Label { text: icon; font.family: icons.name; color: area.containsMouse ? config.accentText : config.text }
                Label { text: label; font.pixelSize: root.px(13); anchors.verticalCenter: parent.verticalCenter; color: area.containsMouse ? config.accentText : config.text } }
            MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: parent.pressed() }
        }
        Power { icon: "\uf186"; label: "Sleep"; visible: sddm.canSuspend; onPressed: sddm.suspend() }
        Power { icon: "\uf021"; label: "Restart"; visible: sddm.canReboot; onPressed: sddm.reboot() }
        Power { icon: "\uf011"; label: "Shut down"; visible: sddm.canPowerOff; onPressed: sddm.powerOff() }
    }

    Rectangle { id: cover; anchors.fill: parent; color: "black"; opacity: 1 }
    NumberAnimation { running: true; target: cover; property: "opacity"; to: 0; duration: 500 }
    NumberAnimation { id: fade; target: cover; property: "opacity"; to: 1; duration: 250 }

    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { var n = new Date(); clock.text = Qt.formatTime(n, "HH:mm"); date.text = Qt.formatDate(n, "dddd, d MMMM") }
    }
    Component.onCompleted: pass.forceActiveFocus()
}
