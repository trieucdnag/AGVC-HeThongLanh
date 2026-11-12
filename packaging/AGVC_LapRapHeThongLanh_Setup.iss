; Bộ cài RIÊNG ứng dụng Lắp ráp hệ thống lạnh – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.0.0 --target windows --goi lap-rap-he-thong-lanh
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Lap rap he thong lanh"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{BB66EFF9-99BD-4B92-92AA-24A252B15BE8}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_LapRapHeThongLanh
DefaultGroupName=AGVC Lắp ráp hệ thống lạnh
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_LapRapHeThongLanh_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Lắp ráp hệ thống lạnh";          Filename: "{app}\AGVC.exe"; Parameters: "LapRapHeThongLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Lắp ráp hệ thống lạnh (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "LapRapHeThongLanh --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Hướng dẫn cài đặt";                     Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Lắp ráp hệ thống lạnh";              Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Lắp ráp hệ thống lạnh";    Filename: "{app}\AGVC.exe"; Parameters: "LapRapHeThongLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "LapRapHeThongLanh"; WorkingDir: "{app}"; Description: "Chạy AGVC - Lắp ráp hệ thống lạnh ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
