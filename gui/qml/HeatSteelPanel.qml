import QtQuick

Item {
    id: root
    required property url shaderUrl
    readonly property bool shaderFailed: surface.status === ShaderEffect.Error
    readonly property string shaderLog: surface.log

    ShaderEffect {
        id: surface
        anchors.fill: parent
        fragmentShader: root.shaderUrl
        property vector2d panelSize: Qt.vector2d(width, height)
    }
}
