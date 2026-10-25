; Bộ cài RIÊNG ứng dụng Mô phỏng máy điều hoà không khí – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.0.0 --target windows --goi mo-phong
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Mo phong may dieu hoa"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{88533D56-5DA5-5F78-9D84-A8510DADC6F2}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_MoPhong
DefaultGroupName=AGVC Mô phỏng
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_MoPhong_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Mô phỏng máy điều hoà";          Filename: "{app}\AGVC.exe"; Parameters: "MoPhong";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Mô phỏng (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "MoPhong --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Hướng dẫn cài đặt";                     Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Mô phỏng";              Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Mô phỏng máy điều hoà";    Filename: "{app}\AGVC.exe"; Parameters: "MoPhong";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "MoPhong"; WorkingDir: "{app}"; Description: "Chạy AGVC - Mô phỏng máy điều hoà ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
