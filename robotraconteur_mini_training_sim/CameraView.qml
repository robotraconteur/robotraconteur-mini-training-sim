// The overhead camera's view of a WorkCell, at the camera resolution. It renders the images the camera service sends:
// in the window (main.qml) and in the hidden window of --headless (camera.qml).

import QtQuick
import QtQuick3D

View3D {
    property WorkCell workCell

    width: panel.cameraWidth
    height: panel.cameraHeight
    importScene: workCell
    camera: workCell ? workCell.captureCamera : null
    environment: SceneEnvironment {
        clearColor: "#8a8f96"
        backgroundMode: SceneEnvironment.Color
        antialiasingMode: SceneEnvironment.MSAA
        antialiasingQuality: SceneEnvironment.High
    }
}
