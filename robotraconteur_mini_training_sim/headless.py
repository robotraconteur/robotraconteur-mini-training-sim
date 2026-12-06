"""--headless: render the overhead camera images without a window.

HeadlessCamera renders camera.qml (the camera view of the work cell) off screen with QQuickRenderControl into a GPU
texture and reads each image back. QQuickWindow.grabWindow() of a hidden window is not enough: it creates and destroys
a renderer for each grab, and Qt Quick 3D only draws the scene in the first one.

Qt Quick 3D needs a GPU API (OpenGL, Direct3D, Metal or Vulkan; a software OpenGL like Mesa llvmpipe works). Qt's
offscreen platform does not provide one, so on Linux it needs a display. start_xvfb() starts an Xvfb virtual display
when there is none.
"""

import os
import shutil
import subprocess
import sys

import shiboken6
from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import (QImage, QRhiColorAttachment, QRhiReadbackDescription, QRhiReadbackResult, QRhiRenderBuffer,
                           QRhiTexture, QRhiTextureRenderTargetDescription)
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtQuick import QQuickRenderControl, QQuickRenderTarget, QQuickWindow


class HeadlessCamera:
    """Renders a QML scene off screen at a fixed size; render() returns the current image.

    context_properties are set on the QML engine (for camera.qml: cellScene and panel). Raises RuntimeError if the
    QML cannot be loaded or there is no GPU API for Qt Quick."""

    def __init__(self, qml_path, context_properties, width, height):
        self._size = QSize(width, height)
        self._control = QQuickRenderControl()
        self._window = QQuickWindow(self._control)
        self._engine = QQmlEngine()
        for name, value in context_properties.items():
            self._engine.rootContext().setContextProperty(name, value)
        component = QQmlComponent(self._engine, QUrl.fromLocalFile(qml_path))
        self._root = component.create()
        if self._root is None:
            raise RuntimeError(f"{qml_path} could not be loaded: {component.errorString()}")
        self._root.setParentItem(self._window.contentItem())
        self._window.resize(self._size)

        if not self._control.initialize():
            raise RuntimeError("Qt Quick could not create a GPU renderer for the camera images. Qt Quick 3D needs "
                               "OpenGL, Direct3D, Metal or Vulkan: on Linux, run with a display (DISPLAY) or Xvfb, "
                               "and do not use QT_QPA_PLATFORM=offscreen")
        rhi = self._rhi = self._control.rhi()
        self._texture = rhi.newTexture(QRhiTexture.Format.RGBA8, self._size, 1,
                                       QRhiTexture.Flag.RenderTarget | QRhiTexture.Flag.UsedAsTransferSource)
        self._depth = rhi.newRenderBuffer(QRhiRenderBuffer.Type.DepthStencil, self._size, 1)
        desc = QRhiTextureRenderTargetDescription(QRhiColorAttachment(self._texture))
        desc.setDepthStencilBuffer(self._depth)
        self._target = rhi.newTextureRenderTarget(desc)
        self._pass = self._target.newCompatibleRenderPassDescriptor()
        self._target.setRenderPassDescriptor(self._pass)
        if not (self._texture.create() and self._depth.create() and self._target.create()):
            raise RuntimeError("The texture for the camera images could not be created")
        self._window.setRenderTarget(QQuickRenderTarget.fromRhiRenderTarget(self._target))

    @property
    def backend(self):
        """The GPU API, for example "OpenGL" """
        return self._rhi.backendName()

    def render(self):
        """Render the scene as it is now and return the image (QImage)"""
        control = self._control
        control.polishItems()
        control.beginFrame()
        control.sync()
        control.render()
        result = QRhiReadbackResult()
        batch = self._rhi.nextResourceUpdateBatch()
        batch.readBackTexture(QRhiReadbackDescription(self._texture), result)
        control.commandBuffer().resourceUpdate(batch)
        # Off screen, endFrame() waits for the GPU, so the readback is complete after it
        control.endFrame()

        size = result.pixelSize
        fmt = QImage.Format.Format_ARGB32 if result.format == QRhiTexture.Format.BGRA8 \
            else QImage.Format.Format_RGBA8888
        data = bytes(result.data)
        image = QImage(data, size.width(), size.height(), size.width() * 4, fmt).copy()
        if self._rhi.isYUpInFramebuffer():
            # OpenGL textures are bottom row first
            image = image.flipped(Qt.Orientation.Vertical) if hasattr(image, "flipped") \
                else image.mirrored(False, True)
        return image

    def close(self):
        """Release the GPU resources and the QML scene, before the context property objects are deleted"""
        if self._root is None:
            return
        for resource in (self._target, self._pass, self._depth, self._texture):
            resource.destroy()
        for obj in (self._root, self._window, self._control, self._engine):
            shiboken6.delete(obj)
        self._root = None


def need_xvfb():
    """True on Linux without a display, where --headless needs Xvfb for OpenGL"""
    return sys.platform.startswith("linux") and not os.environ.get("DISPLAY") \
        and not os.environ.get("WAYLAND_DISPLAY")


def start_xvfb():
    """Start an Xvfb virtual display and set DISPLAY. Returns the Xvfb process, for stop_xvfb().

    -displayfd makes Xvfb choose a free display number and write it to a pipe."""
    xvfb = shutil.which("Xvfb")
    if xvfb is None:
        sys.exit("--headless needs a display to render the camera images with OpenGL, and there is none (DISPLAY and "
                 "WAYLAND_DISPLAY are not set). Install Xvfb (for example: apt install xvfb) so --headless can start "
                 "a virtual display, or set DISPLAY.")
    r, w = os.pipe()
    proc = subprocess.Popen([xvfb, "-displayfd", str(w), "-screen", "0", "1280x800x24", "-nolisten", "tcp"],
                            pass_fds=(w,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(w)
    with os.fdopen(r) as f:
        display = f.readline().strip()
    if not display:
        proc.wait()
        sys.exit(f"Xvfb did not start (exit code {proc.returncode})")
    os.environ["DISPLAY"] = f":{display}"
    return proc


def stop_xvfb(proc):
    if proc is None:
        return
    proc.terminate()
    try:
        proc.wait(5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
