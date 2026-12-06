// The work cell scene, shared by the window (main.qml) and the headless camera (camera.qml): the lights, the robot
// and table meshes from "cellScene" (scene.CellScene), the blocks and place target from "panel" (app.Panel), and the
// overhead camera. Views show it with importScene.

import QtQuick
import QtQuick3D
import MiniTrainingSim

Node {
    // The overhead camera, for CameraView
    property alias captureCamera: captureCamera

    DirectionalLight {
        eulerRotation: Qt.vector3d(-55, 30, 0)
        brightness: 1.0
        ambientColor: Qt.rgba(0.45, 0.45, 0.48, 1.0)
    }
    DirectionalLight {
        eulerRotation: Qt.vector3d(-35, -150, 0)
        brightness: 0.35
    }

    Node {
        // The work cell: Z up, meters
        eulerRotation.x: -90

        Repeater3D {
            model: cellScene.parts
            delegate: Model {
                geometry: CellGeometry { mesh: modelData.mesh }
                position: modelData.position
                rotation: modelData.rotation
                scale: modelData.scale
                materials: PrincipledMaterial {
                    baseColor: modelData.color
                    roughness: 0.85
                    metalness: 0.1
                    cullMode: Material.NoCulling
                }
            }
        }

        Repeater3D {
            model: panel.blocks
            delegate: Model {
                source: "#Cube"
                position: modelData.position
                rotation: modelData.rotation
                scale: Qt.vector3d(modelData.size / 100, modelData.size / 100, modelData.size / 100)
                materials: PrincipledMaterial {
                    baseColor: modelData.color
                    roughness: 0.9
                }
            }
        }

        // Place target outline: [x, y, length x, length y] bars
        Repeater3D {
            model: panel.placeTargetBars
            delegate: Model {
                source: "#Cube"
                position: Qt.vector3d(modelData[0], modelData[1], 0.001)
                scale: Qt.vector3d(modelData[2] / 100, modelData[3] / 100, 0.00002)
                materials: PrincipledMaterial { baseColor: "#1f6feb"; lighting: PrincipledMaterial.NoLighting }
            }
        }

        // Floor under the table legs
        Model {
            source: "#Rectangle"
            position: Qt.vector3d(0.35, 0, -0.74)
            scale: Qt.vector3d(0.05, 0.05, 1)
            materials: PrincipledMaterial { baseColor: "#a9b0b9"; roughness: 1.0; cullMode: Material.NoCulling }
        }

        PerspectiveCamera {
            id: captureCamera
            position: panel.cameraPosition
            rotation: panel.cameraRotation
            fieldOfView: panel.cameraFieldOfView
            clipNear: 0.02
            clipFar: 10
        }
    }
}
