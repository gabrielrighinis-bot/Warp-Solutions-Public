; ============================================================================
; Installation NSIS - WARP (I Am Speed)
; Version: 1.1.0
; ============================================================================

; Compression DOIT etre au debut
SetCompressor /SOLID lzma

; Includes
!include "MUI2.nsh"
!include "LogicLib.nsh"

; Definitions
!define APP_NAME "WARP"
!define APP_DISPLAY_NAME "WARP - I Am Speed"
!define VERSION "1.1.0"
!define PUBLISHER "WARP solutions"
!define INSTALL_DIR "$PROGRAMFILES\WARP"

; Installer attributes
Name "${APP_DISPLAY_NAME} v${VERSION}"
OutFile "..\dist\WARP-setup-${VERSION}.exe"
InstallDir "${INSTALL_DIR}"
RequestExecutionLevel admin

; Pages
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

!insertmacro MUI_LANGUAGE "French"
!insertmacro MUI_LANGUAGE "English"

; Installation section
Section "WARP Application" SecApp
    SectionIn RO
    SetOutPath "$INSTDIR"
    File "..\dist\WARP.exe"
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\${APP_DISPLAY_NAME}.lnk" "$INSTDIR\WARP.exe"
    CreateShortcut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\WARP.exe"
SectionEnd

; Uninstaller section
Section "Uninstall"
    Delete "$INSTDIR\WARP.exe"
    Delete "$SMPROGRAMS\${APP_NAME}\${APP_DISPLAY_NAME}.lnk"
    Delete "$DESKTOP\${APP_NAME}.lnk"
    RMDir "$SMPROGRAMS\${APP_NAME}"
    RMDir "$INSTDIR"
SectionEnd
