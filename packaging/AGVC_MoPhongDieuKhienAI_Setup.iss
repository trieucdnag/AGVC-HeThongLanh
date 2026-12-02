; Bộ cài RIÊNG ứng dụng Mô phỏng điều khiển AI – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.0.0 --target windows --goi mo-phong-dieu-khien-ai
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Mo phong dieu khien AI"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{7436789A-C9DC-41AB-91E6-436E5FE0E1AD}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_MoPhongDieuKhienAI
DefaultGroupName=AGVC Mô phỏng điều khiển AI
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_MoPhongDieuKhienAI_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Mô phỏng điều khiển AI";          Filename: "{app}\AGVC.exe"; Parameters: "MoPhongDieuKhienAI";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Mô phỏng điều khiển AI (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "MoPhongDieuKhienAI --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Hướng dẫn cài đặt";                     Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Mô phỏng điều khiển AI";              Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Mô phỏng điều khiển AI";    Filename: "{app}\AGVC.exe"; Parameters: "MoPhongDieuKhienAI";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "MoPhongDieuKhienAI"; WorkingDir: "{app}"; Description: "Chạy AGVC - Mô phỏng điều khiển AI ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
