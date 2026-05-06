; ============================================================================
; Script d'installation NSIS pour WARP (I Am Speed)
; CrÃ©e un installateur Windows professionnel avec dÃ©sinstallateur
; ============================================================================

; Inclure les headers MUI
!include "MUI2.nsh"
!include "Sections.nsh"
!include "LogicLib.nsh"

; ============================================================================
; DÃ‰FINITIONS
; ============================================================================

!define APP_NAME "WARP"
!define APP_DISPLAY_NAME "WARP - I Am Speed"
!define VERSION "1.1.0"
!define PUBLISHER "WARP solutions"
!define INSTALL_DIR "$PROGRAMFILES\WARP"
!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
!define MUI_ICON "..\assets\icon.ico"

; ============================================================================
; PAGES D'INSTALLATION
; ============================================================================

; Page de bienvenue
!insertmacro MUI_PAGE_WELCOME

; Page de licence (optionnel)
;!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"

; Page de sÃ©lection du rÃ©pertoire d'installation
!insertmacro MUI_PAGE_DIRECTORY

; Page de sÃ©lection des composants
!insertmacro MUI_PAGE_COMPONENTS

; Page de progression d'installation
!insertmacro MUI_PAGE_INSTFILES

; Page de fin
!insertmacro MUI_PAGE_FINISH

; ============================================================================
; PAGES DE DÃ‰SINSTALLATION
; ============================================================================

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; ============================================================================
; LANGUE
; ============================================================================

!insertmacro MUI_LANGUAGE "French"
!insertmacro MUI_LANGUAGE "English"

; ============================================================================
; CONFIGURATION DE L'INSTALLATEUR
; ============================================================================

; Compression - DOIT etre avant toute autre commande
SetCompressor /SOLID lzma

Name "${APP_DISPLAY_NAME} v${VERSION}"
OutFile "..\dist\WARP-setup-${VERSION}.exe"
InstallDir "${INSTALL_DIR}"

; Demander les droits admin
RequestExecutionLevel admin

; ============================================================================
; SECTIONS D'INSTALLATION
; ============================================================================

Section "$(NAME_SecInstall)" SecInstall
    SectionIn RO ; Lecture seule - obligatoire
    
    SetOutPath "${INSTALL_DIR}"
    
    ; Copier l'exÃ©cutable
    File "..\dist\WARP.exe"
    
    ; Copier la configuration
    File "..\config\config.json"
    
    ; Copier le template
    File "..\templates\template.html"
    
    ; Copier les actifs
    CreateDirectory "${INSTALL_DIR}\assets"
    SetOutPath "${INSTALL_DIR}\assets"
    File "..\assets\icon.ico"
    File "..\assets\icon.png"
    
    ; CrÃ©er le rÃ©pertoire pour les logs/data
    CreateDirectory "$APPDATA\WARP"
    CreateDirectory "$APPDATA\WARP\logs"
    CreateDirectory "$APPDATA\WARP\updates"
    
    ; CrÃ©er les raccourcis
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_DISPLAY_NAME}.lnk" \
        "${INSTALL_DIR}\WARP.exe" "" "${INSTALL_DIR}\assets\icon.ico" 0
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\Uninstall.lnk" \
        "${INSTALL_DIR}\uninstall.exe" "" "" 0
    CreateShortCut "$DESKTOP\${APP_DISPLAY_NAME}.lnk" \
        "${INSTALL_DIR}\WARP.exe" "" "${INSTALL_DIR}\assets\icon.ico" 0
    
    ; Enregistrer les informations d'installation
    SetOutPath "${INSTALL_DIR}"
    WriteUninstaller "${INSTALL_DIR}\uninstall.exe"
    
    ; Ajouter Ã  la liste Programs and Features
    WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayName" "${APP_DISPLAY_NAME}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "Publisher" "${PUBLISHER}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "UninstallString" "${INSTALL_DIR}\uninstall.exe"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "InstallLocation" "${INSTALL_DIR}"
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoModify" 1
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoRepair" 1
    
    ; CrÃ©er un fichier de version
    FileOpen $0 "${INSTALL_DIR}\version.txt" w
    FileWrite $0 "WARP v${VERSION}$\r$\nInstalled: $\d$\t$\T$\r$\nInstall Dir: ${INSTALL_DIR}"
    FileClose $0
    
    MessageBox MB_OK "Installation complÃ¨te!$\n$\n${APP_DISPLAY_NAME} a Ã©tÃ© installÃ© avec succÃ¨s.$\nVous pouvez le lancer depuis le menu DÃ©marrer ou le bureau."
SectionEnd

Section /o "CrÃ©er un raccourci Quick Launch" SecQuickLaunch
    CreateShortCut "$QUICKLAUNCH\${APP_DISPLAY_NAME}.lnk" \
        "${INSTALL_DIR}\WARP.exe" "" "${INSTALL_DIR}\assets\icon.ico" 0
SectionEnd

Section /o "Options AvancÃ©es" SecAdvanced
    ; Section vide pour l'instant - peut Ãªtre utilisÃ©e pour des options supplÃ©mentaires
SectionEnd

; ============================================================================
; DESCRIPTIONS DES SECTIONS
; ============================================================================

LangString NAME_SecInstall ${LANG_FRENCH} "Installation Principale"
LangString DESC_SecInstall ${LANG_FRENCH} "Installe ${APP_DISPLAY_NAME} et ses composants essentiels."
LangString DESC_SecQuickLaunch ${LANG_FRENCH} "CrÃ©e un raccourci dans la barre Quick Launch."

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecInstall} $(DESC_SecInstall)
    !insertmacro MUI_DESCRIPTION_TEXT ${SecQuickLaunch} $(DESC_SecQuickLaunch)
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ============================================================================
; SECTION DE DÃ‰SINSTALLATION
; ============================================================================

Section "Uninstall"
    ; ArrÃªter l'application si elle est en cours d'exÃ©cution
    ;ExecWait "taskkill /IM WARP.exe /F"
    
    ; Supprimer les fichiers
    Delete "${INSTALL_DIR}\WARP.exe"
    Delete "${INSTALL_DIR}\config.json"
    Delete "${INSTALL_DIR}\template.html"
    Delete "${INSTALL_DIR}\version.txt"
    Delete "${INSTALL_DIR}\uninstall.exe"
    Delete "${INSTALL_DIR}\assets\icon.ico"
    Delete "${INSTALL_DIR}\assets\icon.png"
    
    ; Supprimer les rÃ©pertoires vides
    RMDir "${INSTALL_DIR}\assets"
    RMDir "${INSTALL_DIR}"
    
    ; Supprimer les raccourcis du menu DÃ©marrer
    Delete "$SMPROGRAMS\${APP_NAME}\${APP_DISPLAY_NAME}.lnk"
    Delete "$SMPROGRAMS\${APP_NAME}\Uninstall.lnk"
    RMDir "$SMPROGRAMS\${APP_NAME}"
    
    ; Supprimer le raccourci du bureau
    Delete "$DESKTOP\${APP_DISPLAY_NAME}.lnk"
    
    ; Supprimer le raccourci Quick Launch
    Delete "$QUICKLAUNCH\${APP_DISPLAY_NAME}.lnk"
    
    ; Supprimer les entrÃ©es de registre
    DeleteRegKey HKLM "${UNINSTALL_KEY}"
    
    MessageBox MB_OK "DÃ©sinstallation terminÃ©e.$\n$\n${APP_DISPLAY_NAME} a Ã©tÃ© supprimÃ© de votre ordinateur."
SectionEnd

; ============================================================================
; FONCTIONS DE RAPPEL
; ============================================================================

Function .onInit
    ; Afficher un message si dÃ©jÃ  installÃ©
    ReadRegStr $0 HKLM "${UNINSTALL_KEY}" "DisplayVersion"
    ${If} $0 != ""
        MessageBox MB_OKCANCEL "Une version de ${APP_NAME} est dÃ©jÃ  installÃ©e.$\n$\nVoulez-vous la remplacer?" IDOK +2
        Abort
    ${EndIf}
FunctionEnd

Function un.onInit
    MessageBox MB_OKCANCEL "ÃŠtes-vous sÃ»r de vouloir dÃ©sinstaller ${APP_DISPLAY_NAME}?" IDOK +2
    Abort
FunctionEnd

; ============================================================================
; FIN DU SCRIPT
; ============================================================================

