import QtQuick

Item {
    id: root
    required property url shaderUrl
    property real materialMode: 0.0
    property color materialColor: "#aaaeb2"
    property real grainStrength: 1.0
    property real chaos: 0.65
    property real curvature: 0.82
    property real roughness: 0.36
    property real anisotropy: 0.75
    property real lightX: 0.40
    property real lightY: 0.40
    property real lightPower: 1.0
    readonly property bool shaderFailed: effect.status === ShaderEffect.Error
    readonly property string shaderLog: effect.log

    ShaderEffect {
        id: effect
        anchors.fill: parent
        fragmentShader: root.shaderUrl
        property vector2d panelSize: Qt.vector2d(width, height)
        property real materialMode: root.materialMode
        property color metalColor: root.materialColor
        property real grainStrength: root.grainStrength
        property real chaos: root.chaos
        property real curvature: root.curvature
        property real roughness: root.roughness
        property real anisotropy: root.anisotropy
        property real lightX: root.lightX
        property real lightY: root.lightY
        property real lightPower: root.lightPower
        onStatusChanged: {
            if (status === ShaderEffect.Error)
                console.error("ShaderEffect:", log)
        }
    }
}
