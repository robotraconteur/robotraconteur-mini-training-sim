# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for the Windows installer. Run from the repository root with the package installed:
#
#   pip install . pyinstaller
#   pyinstaller --noconfirm packaging/pyinstaller/robotraconteur-mini-training-sim.spec
#
# The program is written to dist/robotraconteur-mini-training-sim.

import os
import re
from PyInstaller.utils.hooks import collect_data_files

# The QML files and the device info files, the work cell model and layout, and the standard robdef files
datas = (collect_data_files('robotraconteur_mini_training_sim')
         + collect_data_files('robotraconteur_mini_training_sim_assets')
         + collect_data_files('RobotRaconteurCompanion'))

# PySide6 modules the simulator does not use. Leaving them out keeps their Qt libraries out of the program.
qt_excludes = [
    'PySide6.' + m for m in [
        'Qt3DAnimation', 'Qt3DCore', 'Qt3DExtras', 'Qt3DInput', 'Qt3DLogic', 'Qt3DRender', 'QtBluetooth',
        'QtCharts', 'QtConcurrent', 'QtDataVisualization', 'QtDesigner', 'QtGraphs', 'QtGraphsWidgets', 'QtHelp',
        'QtHttpServer', 'QtLocation', 'QtMultimedia', 'QtMultimediaWidgets', 'QtNfc', 'QtPdf', 'QtPdfWidgets',
        'QtPositioning', 'QtRemoteObjects', 'QtScxml', 'QtSensors', 'QtSerialBus', 'QtSerialPort', 'QtSpatialAudio',
        'QtSql', 'QtStateMachine', 'QtSvgWidgets', 'QtTest', 'QtTextToSpeech', 'QtUiTools', 'QtWebChannel',
        'QtWebEngineCore', 'QtWebEngineQuick', 'QtWebEngineWidgets', 'QtWebSockets', 'QtWebView', 'QtXml',
    ]
]

a = Analysis(
    [os.path.join(SPECPATH, 'run.py')],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=['robotraconteur_mini_training_sim.app'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # The camera only writes JPEG images: leave out Pillow's AVIF plugin (7 MB)
    excludes=qt_excludes + ['PyQt5', 'PyQt6', 'shiboken2', 'tkinter', 'matplotlib', 'IPython', 'PIL._avif'],
    noarchive=False,
)

# PyInstaller collects every QML module when QtQml is used, and with them the Qt libraries they load. Drop the QML
# modules and Qt libraries for features the window does not use (main.qml imports QtQuick, QtQuick.Controls,
# QtQuick.Layouts, QtQuick3D and QtQuick3D.Helpers), and the Qt Quick Controls styles other than Basic and Fusion
# (app.py selects Fusion).
styles = 'FluentWinUI3|Imagine|Material|Universal|Windows|iOS|macOS'
unused = re.compile(
    r'(^|/)qml/(Qt3D|QtBluetooth|QtCharts|QtDataVisualization|QtGraphs|QtLocation|QtMultimedia|QtNfc|QtPositioning'
    r'|QtRemoteObjects|QtScxml|QtSensors|QtSpatialAudio|QtTest|QtTextToSpeech|QtWebChannel|QtWebEngine|QtWebSockets'
    r'|QtWebView|Qt5Compat|Qt/labs|QtQuick/(Dialogs|Pdf|Scene2D|Scene3D|VirtualKeyboard)'
    r'|QtQuick/Controls/(' + styles + r')|QtQuick3D/(Physics|Xr|SpatialAudio))/'
    r'|(^|/)Qt6(3D|Bluetooth|Charts|DataVisualization|Graphs|Location|Multimedia|Nfc|Pdf|Positioning|RemoteObjects'
    r'|Scxml|Sensors|SpatialAudio|TextToSpeech|VirtualKeyboard|WebChannel|WebEngine|WebSockets|WebView'
    r'|Quick3DPhysics|Quick3DXr|QuickDialogs2|Labs|QuickControls2(' + styles + r'))[^/]*\.dll$'
    r'|(^|/)(QtWebEngineProcess\.exe|avcodec|avformat|avutil|swresample|swscale)[^/]*$'
    r'|(^|/)PySide6/(resources|translations/qtwebengine_locales)/', re.IGNORECASE)


def keep(entry):
    return not unused.search(entry[0].replace('\\', '/'))


a.binaries = [e for e in a.binaries if keep(e)]
a.datas = [e for e in a.datas if keep(e)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='robotraconteur-mini-training-sim',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(SPECPATH, '..', 'rricon.ico'),
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='robotraconteur-mini-training-sim',
)
