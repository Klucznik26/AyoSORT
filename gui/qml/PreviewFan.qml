// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import QtQuick

Item {
    id: root
    property var imageUrls: []
    property bool compact: false
    readonly property int count: imageUrls.length
    readonly property real dx: compact ? 10 : 15
    readonly property real dy: compact ? 6 : 10
    readonly property real margin: compact ? 3 : 12
    readonly property real slotWidth: Math.max(0, width - (count - 1) * dx - 2 * margin)
    readonly property real slotHeight: Math.max(0, height - (count - 1) * dy - 2 * margin)
    clip: true

    Repeater {
        model: root.imageUrls
        delegate: Item {
            id: tile
            required property int index
            required property string modelData
            width: root.slotWidth
            height: root.slotHeight
            x: root.margin + index * root.dx
            y: root.margin + (root.count - 1 - index) * root.dy
            visible: root.count > 1 && width > 0 && height > 0

            Rectangle {
                anchors.centerIn: photo
                width: photo.paintedWidth + 8
                height: photo.paintedHeight + 8
                radius: 3
                color: "white"
                visible: photo.status === Image.Ready
                opacity: photo.opacity
            }
            Image {
                id: photo
                anchors.fill: parent
                source: tile.modelData
                sourceSize.width: 512
                sourceSize.height: 512
                fillMode: Image.PreserveAspectFit
                asynchronous: true
                smooth: true
                cache: true
                autoTransform: true
                opacity: status === Image.Ready ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: 140 } }
            }
        }
    }
}
