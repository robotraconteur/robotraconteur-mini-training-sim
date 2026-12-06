// The hidden window of --headless: only the overhead camera view, at the camera resolution. It is never shown; app.py
// renders it with grabWindow() for each camera image.

import QtQuick

Item {
    width: panel.cameraWidth
    height: panel.cameraHeight

    WorkCell { id: workCell }

    CameraView {
        workCell: workCell
    }
}
