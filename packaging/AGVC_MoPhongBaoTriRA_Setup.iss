; Bộ cài RIÊNG ứng dụng Mô phỏng bảo trì máy điều hòa Room Air – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.0.0 --target windows --goi mo-phong-bao-tri-ra
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Mo phong bao tri may dieu hoa RA"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{F0CE2F94-BCCD-43AA-A029-7D4BEB3A62A4}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_MoPhongBaoTriRA
DefaultGroupName=AGVC Mô phỏng bảo trì máy điều hòa Room Air
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_MoPhongBaoTriRA_Setup_Windows_{#MyAppVersion}
SetupIconFile=agvc.ico
WizardImageFile=wizard_large.bmp
WizardSmallImageFile=wizard_small.bmp
UninstallDisplayIcon={app}\agvc.ico
UninstallDisplayName={#MyAppName} {#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Tạo biểu tượng trên Desktop"; GroupDescription: "Biểu tượng:"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AGVC - Mô phỏng bảo trì máy điều hòa Room Air";          Filename: "{app}\AGVC.exe"; Parameters: "MoPhongBaoTriRA";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Mô phỏng bảo trì máy điều hòa Room Air (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "MoPhongBaoTriRA --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Hướng dẫn cài đặt";                     Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Mô phỏng bảo trì máy điều hòa Room Air";              Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Mô phỏng bảo trì máy điều hòa Room Air";    Filename: "{app}\AGVC.exe"; Parameters: "MoPhongBaoTriRA";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "MoPhongBaoTriRA"; WorkingDir: "{app}"; Description: "Chạy AGVC - Mô phỏng bảo trì máy điều hòa Room Air ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
