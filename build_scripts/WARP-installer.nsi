; ============================================================================
; Script d'installation NSIS pour WARP (I Am Speed)
; Crée un installateur Windows professionnel avec désinstallateur
; ============================================================================

; Compression - DOIT etre la toute premiere commande NSIS, avant tout
; !include / !insertmacro qui pourrait ecrire dans le header.
SetCompressor /SOLID lzma

; Inclure les headers MUI
!include "MUI2.nsh"
!include "Sections.nsh"
!include "LogicLib.nsh"
!include "WinMessages.nsh"

; SHChangeNotify pour rafraichir Explorer apres install/uninstall
!define SHCNE_ASSOCCHANGED 0x08000000
!define SHCNF_IDLIST       0x00000000

; ============================================================================
; DÉFINITIONS
; ============================================================================

!define APP_NAME "WARP"
!define APP_DISPLAY_NAME "WARP - I Am Speed"
; VERSION peut etre surchargee via la ligne de commande:
;   makensis /DVERSION=1.2.0 WARP-installer.nsi
!ifndef VERSION
  !define VERSION "1.1.0"
!endif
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

; Page de sélection du répertoire d'installation
!insertmacro MUI_PAGE_DIRECTORY

; Page de sélection des composants
!insertmacro MUI_PAGE_COMPONENTS

; Page de progression d'installation
!insertmacro MUI_PAGE_INSTFILES

; Page de fin
!insertmacro MUI_PAGE_FINISH

; ============================================================================
; PAGES DE DÉSINSTALLATION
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

    ; ----- Pre-install: arreter une instance en cours d'execution -----
    ; (Sinon File "WARP.exe" echoue car le binaire est verrouille)
    DetailPrint "Verification d'instances en cours..."
    nsExec::ExecToLog 'taskkill /IM WARP.exe /F /T'
    Pop $0 ; ignore le code de retour (0=tue, 128=pas de processus)

    ; Forcer l'ecrasement des fichiers existants (mise a jour propre)
    SetOverwrite on

    SetOutPath "${INSTALL_DIR}"

    ; Copier l'exécutable
    File "..\dist\WARP.exe"
    
    ; Copier la configuration
    File "..\config\config.json"
    
    ; Copier le template
    File "..\templates\template.html"
    
    ; Copier les actifs (icone seulement - elle est utilisee pour les raccourcis)
    CreateDirectory "${INSTALL_DIR}\assets"
    SetOutPath "${INSTALL_DIR}\assets"
    File "..\assets\icon.ico"
    
    ; Créer le répertoire pour les logs/data
    CreateDirectory "$APPDATA\WARP"
    CreateDirectory "$APPDATA\WARP\logs"
    CreateDirectory "$APPDATA\WARP\updates"
    
    ; Créer les raccourcis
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
    
    ; Ajouter à la liste Programs and Features
    WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayName" "${APP_DISPLAY_NAME}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "Publisher" "${PUBLISHER}"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "UninstallString" "${INSTALL_DIR}\uninstall.exe"
    WriteRegStr HKLM "${UNINSTALL_KEY}" "InstallLocation" "${INSTALL_DIR}"
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoModify" 1
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoRepair" 1
    
    ; Créer un fichier de version
    FileOpen $0 "${INSTALL_DIR}\version.txt" w
    FileWrite $0 "WARP v${VERSION}$\r$\nInstalled: $\d$\t$\T$\r$\nInstall Dir: ${INSTALL_DIR}"
    FileClose $0

    ; ----- Post-install: rafraichir le cache d'icones Windows -----
    ; Sans ca, l'Explorer peut afficher l'ancienne icone en cache
    ; meme si le nouveau .exe a une icone differente.
    DetailPrint "Rafraichissement du cache d'icones..."
    nsExec::ExecToLog 'ie4uinit.exe -ClearIconCache'
    Pop $0
    nsExec::ExecToLog 'ie4uinit.exe -show'
    Pop $0
    ; Notifier le shell qu'une association/icone a change
    System::Call 'shell32::SHChangeNotify(i ${SHCNE_ASSOCCHANGED}, i ${SHCNF_IDLIST}, i 0, i 0)'

    MessageBox MB_OK "Installation complète!$\n$\n${APP_DISPLAY_NAME} a été installé avec succès.$\nVous pouvez le lancer depuis le menu Démarrer ou le bureau."
SectionEnd

Section /o "Créer un raccourci Quick Launch" SecQuickLaunch
    CreateShortCut "$QUICKLAUNCH\${APP_DISPLAY_NAME}.lnk" \
        "${INSTALL_DIR}\WARP.exe" "" "${INSTALL_DIR}\assets\icon.ico" 0
SectionEnd

Section /o "Options Avancées" SecAdvanced
    ; Section vide pour l'instant - peut être utilisée pour des options supplémentaires
SectionEnd

; ============================================================================
; DESCRIPTIONS DES SECTIONS
; ============================================================================

LangString NAME_SecInstall ${LANG_FRENCH} "Installation Principale"
LangString DESC_SecInstall ${LANG_FRENCH} "Installe ${APP_DISPLAY_NAME} et ses composants essentiels."
LangString DESC_SecQuickLaunch ${LANG_FRENCH} "Crée un raccourci dans la barre Quick Launch."

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecInstall} $(DESC_SecInstall)
    !insertmacro MUI_DESCRIPTION_TEXT ${SecQuickLaunch} $(DESC_SecQuickLaunch)
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ============================================================================
; SECTION DE DÉSINSTALLATION
; ============================================================================

Section "Uninstall"
    ; Arrêter l'application si elle est en cours d'exécution
    nsExec::ExecToLog 'taskkill /IM WARP.exe /F /T'
    Pop $0

    ; Supprimer les fichiers
    Delete "${INSTALL_DIR}\WARP.exe"
    Delete "${INSTALL_DIR}\config.json"
    Delete "${INSTALL_DIR}\template.html"
    Delete "${INSTALL_DIR}\version.txt"
    Delete "${INSTALL_DIR}\uninstall.exe"
    Delete "${INSTALL_DIR}\assets\icon.ico"
    
    ; Supprimer les répertoires vides
    RMDir "${INSTALL_DIR}\assets"
    RMDir "${INSTALL_DIR}"
    
    ; Supprimer les raccourcis du menu Démarrer
    Delete "$SMPROGRAMS\${APP_NAME}\${APP_DISPLAY_NAME}.lnk"
    Delete "$SMPROGRAMS\${APP_NAME}\Uninstall.lnk"
    RMDir "$SMPROGRAMS\${APP_NAME}"
    
    ; Supprimer le raccourci du bureau
    Delete "$DESKTOP\${APP_DISPLAY_NAME}.lnk"
    
    ; Supprimer le raccourci Quick Launch
    Delete "$QUICKLAUNCH\${APP_DISPLAY_NAME}.lnk"
    
    ; Supprimer les entrées de registre
    DeleteRegKey HKLM "${UNINSTALL_KEY}"

    ; Rafraichir le cache d'icones et notifier le shell
    nsExec::ExecToLog 'ie4uinit.exe -ClearIconCache'
    Pop $0
    System::Call 'shell32::SHChangeNotify(i ${SHCNE_ASSOCCHANGED}, i ${SHCNF_IDLIST}, i 0, i 0)'

    MessageBox MB_OK "Désinstallation terminée.$\n$\n${APP_DISPLAY_NAME} a été supprimé de votre ordinateur."
SectionEnd

; ============================================================================
; FONCTIONS DE RAPPEL
; ============================================================================

Function .onInit
    ; Detecter une installation existante et proposer un upgrade silencieux
    ; (au lieu d'avorter completement, ce qui empechait toute mise a jour).
    ReadRegStr $0 HKLM "${UNINSTALL_KEY}" "DisplayVersion"
    ${If} $0 != ""
        MessageBox MB_YESNOCANCEL|MB_ICONQUESTION \
            "${APP_NAME} v$0 est deja installe.$\n$\n\
             Voulez-vous le mettre a jour vers v${VERSION} ?$\n$\n\
             [Oui]    Mettre a jour (recommande)$\n\
             [Non]    Reinstaller (sans desinstaller)$\n\
             [Annuler] Quitter" \
            IDYES upgrade IDNO reinstall
        Abort
    upgrade:
        ; Lancer le desinstalleur silencieusement avant install
        ReadRegStr $1 HKLM "${UNINSTALL_KEY}" "UninstallString"
        ReadRegStr $2 HKLM "${UNINSTALL_KEY}" "InstallLocation"
        ${If} $1 != ""
            DetailPrint "Desinstallation de la version precedente..."
            ; /S = silent, _?=$2 garde l'uninstaller a son emplacement
            ; pour qu'il puisse etre execute (sinon il s'auto-supprime).
            ExecWait '"$1" /S _?=$2'
            ; Nettoyer l'uninstaller residuel
            Delete "$1"
            RMDir "$2"
        ${EndIf}
    reinstall:
        ; Continue l'installation
    ${EndIf}
FunctionEnd

Function un.onInit
    MessageBox MB_OKCANCEL "Êtes-vous sûr de vouloir désinstaller ${APP_DISPLAY_NAME}?" IDOK +2
    Abort
FunctionEnd

; ============================================================================
; FIN DU SCRIPT
; ============================================================================

