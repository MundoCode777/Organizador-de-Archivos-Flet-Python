; Instalador de Windows (Inno Setup 6). Se compila con:  python crear_exe.py
; (o a mano, después de generar dist/: iscc /DVersion=2.1.0 instalador.iss)

#define Nombre "Administrador de Archivos Inteligente"
#define Exe Nombre + ".exe"
#ifndef Version
  #define Version "2.1.0"
#endif

[Setup]
; No cambiar AppId: así Windows reconoce las actualizaciones como el mismo programa
AppId={{8F3C2A71-5D4E-4B9A-A6C1-3E7F0B2D9C55}
AppName={#Nombre}
AppVersion={#Version}
AppVerName={#Nombre} {#Version}
AppPublisher=SAVC16 y MundoCode777
AppPublisherURL=https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python
AppSupportURL=https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python/issues
AppUpdatesURL=https://github.com/MundoCode777/Organizador-de-Archivos-Flet-Python/releases
DefaultDirName={autopf}\{#Nombre}
DefaultGroupName={#Nombre}
DisableProgramGroupPage=yes
; Se instala solo para el usuario actual (sin pedir permisos de administrador),
; pero se puede elegir "para todos los usuarios" en el primer paso.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=dist
OutputBaseFilename=Instalar-Administrador-de-Archivos-v{#Version}
SetupIconFile=assets\app.ico
UninstallDisplayIcon={app}\{#Exe}
UninstallDisplayName={#Nombre}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "escritorio"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\{#Nombre}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#Nombre}"; Filename: "{app}\{#Exe}"
Name: "{autodesktop}\{#Nombre}"; Filename: "{app}\{#Exe}"; Tasks: escritorio

[Run]
Filename: "{app}\{#Exe}"; Description: "{cm:LaunchProgram,{#Nombre}}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; Cierra la app (puede seguir abierta en la bandeja con el Modo Vigilante)
Filename: "{sys}\taskkill.exe"; Parameters: "/F /T /IM ""{#Exe}"""; Flags: runhidden; RunOnceId: "CerrarApp"

[Registry]
; Quita "Iniciar con Windows" al desinstalar (la app lo guarda en esta clave)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "AdministradorArchivosInteligente"; Flags: uninsdeletevalue dontcreatekey

[Code]
// Al actualizar, cierra la versión abierta (también la de la bandeja) antes de copiar archivos
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Codigo: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /T /IM "{#Exe}"', '', SW_HIDE, ewWaitUntilTerminated, Codigo);
  Result := '';
end;
