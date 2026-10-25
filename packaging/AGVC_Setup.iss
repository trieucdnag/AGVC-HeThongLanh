; Bộ cài AGVC cho Windows – biên dịch bằng Inno Setup 6:
;   ISCC /DMyAppVersion=1.0.0 /DSourceDir=..\packaging\dist\AGVC AGVC_Setup.iss
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "dist\AGVC"
#endif
#define MyAppName "AGVC lgP-h"
#define MyPublisher "Bo mon Dien lanh - Truong Cao dang nghe An Giang"

[Setup]
AppId={{786F9E35-D87D-5581-ADE5-AD5BC9F6C598}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyPublisher}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\AGVC
DefaultGroupName=AGVC lgP-h
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=AGVC_Setup_Windows_{#MyAppVersion}
SetupIconFile=agvc.ico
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
Name: "{group}\AGVC - Một cấp nén";        Filename: "{app}\AGVC.exe"; Parameters: "Motcap";   WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Kho đông kho mát";   Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh";  WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Hai cấp nén";        Filename: "{app}\AGVC.exe"; Parameters: "HaiCap";   WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Ghép tầng";          Filename: "{app}\AGVC.exe"; Parameters: "GhepTang"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\AGVC - Webapp phòng lab (LAN)"; Filename: "{app}\AGVC.exe"; Parameters: "--lan"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"
Name: "{group}\Thư mục cấu hình AGVC";     Filename: "{app}\apps"
Name: "{group}\Hướng dẫn cài đặt";         Filename: "{app}\HUONG_DAN_CAI_DAT.txt"
Name: "{group}\Gỡ cài đặt AGVC";           Filename: "{uninstallexe}"
Name: "{autodesktop}\AGVC - Một cấp nén";      Filename: "{app}\AGVC.exe"; Parameters: "Motcap";   WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon
Name: "{autodesktop}\AGVC - Kho đông kho mát"; Filename: "{app}\AGVC.exe"; Parameters: "KhoLanh";  WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon
Name: "{autodesktop}\AGVC - Hai cấp nén";      Filename: "{app}\AGVC.exe"; Parameters: "HaiCap";   WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon
Name: "{autodesktop}\AGVC - Ghép tầng";        Filename: "{app}\AGVC.exe"; Parameters: "GhepTang"; WorkingDir: "{app}"; IconFilename: "{app}\agvc.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AGVC.exe"; Parameters: "Motcap"; WorkingDir: "{app}"; Description: "Chạy AGVC - Một cấp nén ngay"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
var
  PwdPage: TInputQueryWizardPage;

procedure InitializeWizard;
begin
  PwdPage := CreateInputQueryPage(wpSelectTasks,
    'Kết nối HiveMQ (không bắt buộc)',
    'Mật khẩu để nhận dữ liệu thời gian thực từ mô hình (chế độ MQTT – HiveMQ).',
    'Để trống nếu chỉ dùng chế độ Nhập tay. Có thể bổ sung sau trong file config.json của từng ứng dụng (Start Menu → Thư mục cấu hình AGVC).');
  PwdPage.Add('Mật khẩu HiveMQ:', True);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and (Trim(PwdPage.Values[0]) <> '') then
    SaveStringToFile(ExpandConstant('{app}\hivemq_password.txt'), Trim(PwdPage.Values[0]), False);
end;
