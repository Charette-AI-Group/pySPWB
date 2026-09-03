; Windows installer for the Signal Processing Work Bench. Inno Setup 6:
;
;     ISCC.exe installer\spwb.iss
;
; It expects dist\SPWB\ to exist - build that first with spwb.spec, or run
; tools\build_installer.py, which does both in the right order. The version is
; passed in by that script so it can never disagree with app_config; the
; default below is only what a bare ISCC run would produce.
;
; Why an installer at all, when the zip already works: unzipping a 237 MB
; folder and finding SPWB.exe inside it is a step that loses people, and the
; result has no Start-menu entry, no desktop shortcut and no way to remove it
; except deleting a folder they have to find again. The zip stays for anyone
; who prefers it - a portable copy on a measurement laptop is a real use.
;
; Per-user by design. SPWB analyses files a person already has and writes only
; to APPDATA; nothing it does needs machine-wide rights. Asking for an
; administrator to install a signal analyser is how a free tool becomes
; something a corporate IT department has to approve first, which for most of
; the people this is aimed at means never.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

#define AppName "Signal Processing Work Bench"
#define ShortName "SPWB"
#define Publisher "Charette AI Group, LLC"
#define AppUrl "https://github.com/Charette-AI-Group/pySPWB"
#define SiteUrl "https://charette-ai-group.github.io/pySPWB/"
#define ExeName "SPWB.exe"
#define BundleDir "..\dist\SPWB"

[Setup]
; Fixed for the life of the application. This is what lets version 1.2 replace
; version 1.1 rather than install beside it, and what the uninstaller is found
; by. Never regenerate it.
AppId={{CCF64327-89ED-4CC8-85DB-5D31F63BE403}
AppName={#AppName}
AppVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
AppPublisher={#Publisher}
AppPublisherURL={#SiteUrl}
AppSupportURL={#AppUrl}/issues
AppUpdatesURL={#AppUrl}/releases
DefaultDirName={autopf}\{#ShortName}
DefaultGroupName={#ShortName}
DisableProgramGroupPage=yes
SetupIconFile=..\src\spwb\resources\spwb.ico
UninstallDisplayIcon={app}\{#ExeName}
UninstallDisplayName={#AppName}
OutputDir=..\dist
OutputBaseFilename=SPWBSetup-{#AppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; Per-user, so there is no UAC prompt and no Program Files. With
; PrivilegesRequired=lowest, {autopf} resolves to the user's own programs
; folder rather than C:\Program Files.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Shown on the first page, so MIT is read before anything is written.
LicenseFile=..\LICENSE

; A running copy holds its own files open, and replacing them mid-upgrade
; fails with a message about a file in use that explains nothing. Inno's
; Restart Manager integration detects that and offers to close it.
;
; FRWB matches its window by exact title instead. That approach does not
; transfer here: SPWB opens five different window types and numbers each
; instance, so its titles look like "SPWB - Time Data Processing  [TDP 00]"
; and there is no single string to match. Restart Manager works off the files
; actually held open, which is the thing that matters anyway.
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\{#ShortName}"; Filename: "{app}\{#ExeName}"
Name: "{group}\Uninstall {#ShortName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#ShortName}"; Filename: "{app}\{#ExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#ExeName}"; Description: "Start {#ShortName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; PyInstaller's own directory, which the installer wrote and the uninstaller
; should take back. Deliberately NOT the settings under APPDATA: an uninstall
; that silently discards someone's remembered folders and graph palette is a
; nasty surprise, and reinstalling is the commonest reason to uninstall.
Type: filesandordirs; Name: "{app}\_internal"
