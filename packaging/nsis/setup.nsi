; NSIS installer for the Robot Raconteur Mini Training Simulator. Build the PyInstaller program first (see
; packaging/pyinstaller/robotraconteur-mini-training-sim.spec), then run makensis setup.nsi in this folder.

!searchparse /file ../../robotraconteur_mini_training_sim/__init__.py '__version__ = "' VERSIONMAJOR '.' VERSIONMINOR '.' VERSIONBUILD '"'

!define APPNAME "Robot Raconteur Mini Training Simulator"
!define COMPANYNAME "Robot Raconteur"
!define EXENAME "robotraconteur-mini-training-sim.exe"

!include "MUI2.nsh"
!include LogicLib.nsh
!include x64.nsh

Name "${APPNAME}"
Outfile "robotraconteur-mini-training-sim-${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}-setup-win64.exe"
InstallDir "$PROGRAMFILES64\${COMPANYNAME}\${APPNAME}"
RequestExecutionLevel admin

!define MUI_WELCOMEPAGE_TITLE "Welcome to the ${APPNAME}"
!define MUI_WELCOMEPAGE_TEXT "This wizard will guide you through the installation of the ${APPNAME}: a simulated UR5e robot, vacuum gripper and overhead camera using the Robot Raconteur standard types."
!define MUI_FINISHPAGE_TITLE "Installation Complete"
!define MUI_FINISHPAGE_TEXT "The ${APPNAME} has been installed. Start it from the Start menu."
!define MUI_ICON "..\rricon.ico"
!define MUI_UNICON "..\rricon.ico"
!define MUI_ABORTWARNING

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "license.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"

Section

    ${IfNot} ${RunningX64}
        MessageBox MB_OK|MB_ICONSTOP "This program requires a 64-bit system."
        Abort
    ${EndIf}

    SetRegView 64
    SetOutPath $INSTDIR

    ; File /r only adds and overwrites: remove the files of an earlier version first
    RMDir /r "$INSTDIR\_internal"
    ; Read the program from the repository root, so the source paths are not "packaging\nsis\..\..\dist\..." (Qt's
    ; file paths are long, and makensis cannot open files with paths over 260 characters)
    !cd "..\.."
    File /r "dist\robotraconteur-mini-training-sim\*"
    !cd "packaging\nsis"

    CreateDirectory "$SMPROGRAMS\${COMPANYNAME}"
    CreateShortCut "$SMPROGRAMS\${COMPANYNAME}\${APPNAME}.lnk" "$INSTDIR\${EXENAME}"

    WriteRegStr HKCU "Software\${COMPANYNAME}\${APPNAME}" "" $INSTDIR
    WriteUninstaller "$INSTDIR\Uninstaller.exe"

    !define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
    WriteRegStr HKCU "${UNINSTKEY}" "DisplayName" "${APPNAME}"
    WriteRegStr HKCU "${UNINSTKEY}" "UninstallString" "$INSTDIR\Uninstaller.exe"
    WriteRegDWORD HKCU "${UNINSTKEY}" "NoModify" 1
    WriteRegDWORD HKCU "${UNINSTKEY}" "NoRepair" 1
    WriteRegStr HKCU "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\${EXENAME}"
    WriteRegStr HKCU "${UNINSTKEY}" "DisplayVersion" "${VERSIONMAJOR}.${VERSIONMINOR}.${VERSIONBUILD}"
    WriteRegStr HKCU "${UNINSTKEY}" "Publisher" "${COMPANYNAME}"
    WriteRegStr HKCU "${UNINSTKEY}" "VersionMajor" "${VERSIONMAJOR}"
    WriteRegStr HKCU "${UNINSTKEY}" "VersionMinor" "${VERSIONMINOR}"

SectionEnd

Section "Uninstall"

    SetRegView 64

    Delete "$SMPROGRAMS\${COMPANYNAME}\${APPNAME}.lnk"
    RMDir "$SMPROGRAMS\${COMPANYNAME}"

    DeleteRegKey HKCU "Software\${COMPANYNAME}\${APPNAME}"
    DeleteRegKey HKCU "${UNINSTKEY}"

    Delete "$INSTDIR\${EXENAME}"
    RMDir /r "$INSTDIR\_internal"
    Delete "$INSTDIR\Uninstaller.exe"
    RMDir "$INSTDIR"

SectionEnd
