; Bộ cài RIÊNG ứng dụng Mô hình điều khiển và giả lập sự cố hệ thống kho lạnh – biên dịch bằng Inno Setup 6:
;   python packaging/build.py --version 1.0.0 --target windows --goi dieu-khien-su-co-kho-lanh
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC Dieu khien su co kho lanh"
#define MyPublisher "Truong Cao dang nghe An Giang - Bo mon Dien lanh - ThS. Le Vinh Trieu"

[Setup]
AppId={{724D5429-16AB-55C0-9B90-5E86C5217B0C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC_DieuKhienSuCoKhoLanh
DefaultGroupName=AGVC Điều khiển và giả lập sự cố kho lạnh
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_DieuKhienSuCoKhoLanh_Setup_Windows_{#MyAppVersion}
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
Name: "{group}\AGVC - Điều khiển và giả lập sự cố kho lạnh";          Filename: "{app}\AGVC.exe"; Parameters: "DieuKhienSuCoKhoLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Điều khiển và giả lập sự cố kho lạnh (phòng lab, mạng LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "DieuKhienSuCoKhoLanh --lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Hướng dẫn cài đặt";                     Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC Điều khiển và giả lập sự cố kho lạnh";              Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Điều khiển và giả lập sự cố kho lạnh";    Filename: "{app}\AGVC.exe"; Parameters: "DieuKhienSuCoKhoLanh";       WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "DieuKhienSuCoKhoLanh"; WorkingDir: "{app}"; Description: "Chạy AGVC - Điều khiển và giả lập sự cố kho lạnh ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
