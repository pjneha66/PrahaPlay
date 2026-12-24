; PrahaPlay's Windows setup: for the one who installs it, no administrator needed.
; Into %LOCALAPPDATA%\Programs\PrahaPlay, where the app can also put its own updates.
; Built on a Mac by tools/windows-setup.sh:  makensis -DVERSION=... -DAPPDIR=... -DOUT=... setup.nsi
Unicode true
!include "MUI2.nsh"

Name "PrahaPlay"
OutFile "${OUT}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\PrahaPlay"
InstallDirRegKey HKCU "Software\PrahaPlay" "InstallDir"
SetCompressor /SOLID lzma
BrandingText "PrahaPlay ${VERSION}"
VIProductVersion "${NUMERIC}.0"
VIAddVersionKey "ProductName" "PrahaPlay"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "FileDescription" "PrahaPlay setup"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "LegalCopyright" "GPL-3.0"

!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\PrahaPlay.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open PrahaPlay"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "PrahaPlay" Main
  SectionIn RO
  ; One open copy would hold its files: it is asked to close first.
  nsExec::Exec 'taskkill /IM PrahaPlay.exe'
  Sleep 800
  SetOutPath "$INSTDIR"
  File /r "${APPDIR}\*"
  WriteUninstaller "$INSTDIR\Uninstall PrahaPlay.exe"
  CreateShortcut "$SMPROGRAMS\PrahaPlay.lnk" "$INSTDIR\PrahaPlay.exe"
  WriteRegStr HKCU "Software\PrahaPlay" "InstallDir" "$INSTDIR"
  !define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\PrahaPlay"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "PrahaPlay"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "Latrixz"
  WriteRegStr HKCU "${UNINST}" "URLInfoAbout" "https://github.com/teamflocks/prahaplay"
  WriteRegStr HKCU "${UNINST}" "HelpLink" "https://t.me/prahaplay"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\PrahaPlay.exe"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall PrahaPlay.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Shortcut on the desktop" Desk
  CreateShortcut "$DESKTOP\PrahaPlay.lnk" "$INSTDIR\PrahaPlay.exe"
SectionEnd

Section "Uninstall"
  nsExec::Exec 'taskkill /IM PrahaPlay.exe'
  Sleep 800
  Delete "$SMPROGRAMS\PrahaPlay.lnk"
  Delete "$DESKTOP\PrahaPlay.lnk"
  ; Only what setup put there: the folder may have been chosen with other things in it.
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\runtime"
  Delete "$INSTDIR\PrahaPlay.exe"
  Delete "$INSTDIR\Uninstall PrahaPlay.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PrahaPlay"
  DeleteRegKey HKCU "Software\PrahaPlay"
  DeleteRegKey HKCU "Software\Classes\prahaplay"
SectionEnd
