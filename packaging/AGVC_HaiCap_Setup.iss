; Bộ cài RIÊNG ứng dụng AGVC – Hai cấp nén – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.1.0 --target windows --goi hai-cap
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Hai cap nen"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{A4FEA512-A712-5E66-97B9-46CA1BC26752}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_HaiCap
DefaultGroupName=AGVC Hai cấp nén
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_HaiCap_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Hai cấp nén";                    Filename: "{app}\AGVC.exe"; Parameters: "HaiCap";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Hai cấp nén (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "HaiCap --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Thư mục cấu hình";                 Filename: "{app}\apps\AGVC_HaiCap"
Name: "{group}\Hướng dẫn cài đặt";                Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Hai cấp nén";            Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Hai cấp nén";               Filename: "{app}\AGVC.exe"; Parameters: "HaiCap";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "HaiCap"; WorkingDir: "{app}"; Description: "Chạy AGVC - Hai cấp nén ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
