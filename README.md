<p align="center"><img src="https://raw.githubusercontent.com/robotraconteur/robotraconteur-mini-training-sim/main/docs/figures/logo-header.svg"></p>

# Robot Raconteur Mini Training Simulator

<p align="center"><img src="https://raw.githubusercontent.com/robotraconteur/robotraconteur-mini-training-sim/main/docs/figures/screenshot.png" width="480" alt="The mini training simulator window"></p>

A small desktop simulator with a Universal Robots UR5e robot, a vacuum gripper, three blocks on a table, and an
overhead camera. It is a lightweight stand-in for
[robotraconteur_training_sim](https://github.com/robotraconteur-contrib/robotraconteur_training_sim): it has no
physics engine and does not need Gazebo or ROS, but it uses the same Robot Raconteur standard types and the same
URLs, so the Robot Raconteur
[standard devices examples](https://github.com/robotraconteur/robotraconteur/tree/master/examples/standard_devices) work with it
unchanged.

| Device | URL | Type |
|---|---|---|
| UR5e robot | `rr+tcp://localhost:52511?service=robot` | `com.robotraconteur.robotics.robot.Robot` |
| Vacuum gripper | `rr+tcp://localhost:52521?service=gripper` | `com.robotraconteur.robotics.tool.Tool` |
| Overhead camera | `rr+tcp://localhost:59823?service=camera` | `com.robotraconteur.imaging.Camera` |

The same work cell runs in the browser on the
[Robot Raconteur live demo](https://github.com/robotraconteur/robotraconteur_live_demo) UR5e page.

## Installing

**Windows:** download the installer (`robotraconteur-mini-training-sim-<version>-setup-win64.exe`) from the
[Releases](https://github.com/robotraconteur/robotraconteur-mini-training-sim/releases) page and start the simulator
from the Start menu. Python is not needed.

**Python (Windows, Linux, macOS):** Python 3.9 or newer is required. Install the simulator from PyPI in a virtual
environment:

```sh
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install robotraconteur-mini-training-sim
robotraconteur-mini-training-sim
```

`python -m robotraconteur_mini_training_sim` also starts the simulator.

## Running

A window shows the work cell. Drag to rotate the view, scroll to zoom. Hold the joint buttons to jog the robot,
and use the buttons below them to turn the gripper on and off, halt, enable, or reset the scene. Close the window or
press Ctrl+C in the terminal to stop the simulator.

Then run a client, for example from the
[standard devices examples](https://github.com/robotraconteur/robotraconteur/tree/master/examples/standard_devices) in a clone of
the [Robot Raconteur repository](https://github.com/robotraconteur/robotraconteur):

```sh
cd robotraconteur/examples/standard_devices/robot/python
python robot_client_trajectory.py ur
```

The vacuum gripper picks up a block when it is turned on (`close()`) with the suction cup touching the top of the
block, and drops it when it is turned off (`open()`). The camera images are rendered by the 3D view in the window,
so the camera only works while the window is open (or in headless mode).

### Headless mode

For automated tests and CI, `--headless` runs the simulator without a window:

```sh
robotraconteur-mini-training-sim --headless
```

The services are the same, and the camera images are rendered off screen, so they look the same as in the window.
Stop the simulator with Ctrl+C or SIGTERM.

Qt Quick 3D still needs a GPU API (OpenGL, Direct3D, Metal or Vulkan; software OpenGL such as Mesa llvmpipe works).
On Windows and macOS, and on Linux with a desktop session, it uses the display's GPU API without opening a window.
On Linux without a display (`DISPLAY` and `WAYLAND_DISPLAY` not set), for example in CI or a container, `--headless`
starts its own [Xvfb](https://www.x.org/releases/current/doc/man/man1/Xvfb.1.xhtml) virtual display and stops it on
exit, so Xvfb must be installed (for example `sudo apt install xvfb`). Qt's `QT_QPA_PLATFORM=offscreen` cannot be used:
it has no GPU API, and the camera images would be blank.

## Files

- [pyproject.toml](pyproject.toml) - The package definition and its dependencies
- [robotraconteur_mini_training_sim/app.py](robotraconteur_mini_training_sim/app.py) - The desktop application: runs
  the simulation and the window in the same process
- [robotraconteur_mini_training_sim/main.qml](robotraconteur_mini_training_sim/main.qml) - The window: the work cell in
  Qt Quick 3D, the camera view, and the jog and gripper controls
- [robotraconteur_mini_training_sim/WorkCell.qml](robotraconteur_mini_training_sim/WorkCell.qml) and
  [CameraView.qml](robotraconteur_mini_training_sim/CameraView.qml) - The work cell scene and the overhead camera
  view, used by the window and by headless mode
- [robotraconteur_mini_training_sim/headless.py](robotraconteur_mini_training_sim/headless.py) and
  [camera.qml](robotraconteur_mini_training_sim/camera.qml) - Headless mode: renders the camera view off screen, and
  starts Xvfb on Linux without a display
- [robotraconteur_mini_training_sim/scene.py](robotraconteur_mini_training_sim/scene.py) - Loads the work cell model
  and moves the robot links to the joint angles
- [robotraconteur_mini_training_sim/ur5e_sim.py](robotraconteur_mini_training_sim/ur5e_sim.py) - The simulated
  robot (using [robotraconteur_abstract_robot](https://github.com/robotraconteur/robotraconteur_abstract_robot_python)),
  vacuum gripper, and camera services
- [robotraconteur_mini_training_sim/config](robotraconteur_mini_training_sim/config) - The device info files for
  the robot, gripper, and camera

The UR5e work cell model (`ur5e_scene.glb`) and the work cell layout (`cell.json`) come from the
[robotraconteur-mini-training-sim-assets](https://pypi.org/project/robotraconteur-mini-training-sim-assets/)
package, which is installed as a dependency.

## Development

Clone this repository and install it in editable mode, so changes take effect without reinstalling:

```sh
git clone https://github.com/robotraconteur/robotraconteur-mini-training-sim.git
cd robotraconteur-mini-training-sim
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -e .
```

[test/run_test.sh](test/run_test.sh) tests the simulator in podman on Linux: it runs the simulator under Xvfb and
runs the standard devices robot and camera clients against it, then runs it with `--headless` without a display.

The Windows installer is built by the [installers](.github/workflows/installers.yml) workflow with PyInstaller
([packaging/pyinstaller](packaging/pyinstaller)) and NSIS ([packaging/nsis](packaging/nsis)). Publishing a GitHub
release attaches the installer to the release and publishes the package to PyPI. The release tag must be the
version in [robotraconteur_mini_training_sim/\_\_init\_\_.py](robotraconteur_mini_training_sim/__init__.py), for
example `0.3.0`.

## Troubleshooting

- Run `robotraconteur-mini-training-sim --debug` from a terminal to print the messages between the window and the
  simulation.
- The camera images are rendered by the camera view in the window, so the camera only works while the window is
  shown on the screen (not minimized). Headless mode (`--headless`) does not have this limitation.
- On Linux, when started from a terminal inside a Snap application such as the VS Code Snap, the window may crash
  with `GLib-GIO-ERROR ... does not contain a key named 'antialiasing'`. The Snap's environment variables point Qt to
  the wrong GNOME settings. Start the simulator from a regular terminal instead.
- If the 3D view stays empty or OpenGL errors are printed on Linux, for example in a virtual machine, try software
  rendering: `LIBGL_ALWAYS_SOFTWARE=1 robotraconteur-mini-training-sim`.

## License

Apache 2.0. The work cell model and layout in robotraconteur-mini-training-sim-assets include third-party files under
the MIT and BSD 3-Clause licenses; see that package for details.
