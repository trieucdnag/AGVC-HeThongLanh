; Bộ cài RIÊNG ứng dụng AGVC – Kho đông – kho mát – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.1.0 --target windows --goi kho-lanh
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Kho dong - kho mat"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{D24E0328-4719-50E9-8A16-4994DDFBEC6D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_KhoLanh
DefaultGroupName=AGVC Kho đông – kho mát
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_KhoLanh_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Kho đông – kho mát";                    Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Kho đông – kho mát (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Thư mục cấu hình";                 Filename: "{app}\apps\AGVC_KhoLanh"
Name: "{group}\Hướng dẫn cài đặt";                Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Kho đông – kho mát";            Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Kho đông – kho mát";               Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh"; WorkingDir: "{app}"; Description: "Chạy AGVC - Kho đông – kho mát ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
