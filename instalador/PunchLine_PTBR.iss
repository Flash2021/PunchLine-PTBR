; Instalador da tradução PT-BR de Punch Line
; Compilar: ISCC.exe PunchLine_PTBR.iss   (antes: ferramentas\grava_l7c.py aplica ... e build_instalador.py)
; A tradução acrescenta dados no fim de app\data.l7c e troca o cabeçalho; desinstalar = cortar e devolver o cabeçalho.

#define AppVer "1.0"
#define Repo "PunchLine-PTBR"

#ifdef Teste
  #define MeuId "{{7D0C2B53-0000-4E0B-9F35-5A1C93E7B6AA}"
#else
  #define MeuId "{{7D0C2B53-6A1F-4E0B-9F35-5A1C93E7B6D4}"
#endif

[Setup]
AppId={#MeuId}
AppName=Punch Line - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Punch Line - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Punch Line - Tradução PT-BR
PrivilegesRequired=admin
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=PunchLine_Traducao_PTBR_v{#AppVer}
#endif
; pacote maior (360 MB) + arquivos de trabalho enquanto os vídeos são remontados (até 4 ao mesmo tempo)
ExtraDiskSpaceRequired=6000000000
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar a tradução para português do Brasil de Punch Line (versão Steam): textos, menus, imagens com texto e legendas dos vídeos.%n%nA tradução ocupa o lugar do inglês; a dublagem continua em japonês.%n%nOs vídeos são remontados no seu computador, a partir dos arquivos do próprio jogo: essa parte leva alguns minutos.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=A tradução PT-BR de Punch Line foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
FinishedLabelNoIcons=A tradução PT-BR de Punch Line foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
Source: "arquivos\ptbr.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\cabecalho_ptbr.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\cabecalho_original.bin"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "motor\MontaVideos.exe"; DestDir: "{tmp}\motor"; Flags: deleteafterinstall
Source: "motor\ffmpeg.exe"; DestDir: "{tmp}\motor"; Flags: deleteafterinstall
Source: "motor\FFMPEG_LICENCA.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "arquivos\videos\*"; DestDir: "{tmp}\videos"; Flags: deleteafterinstall nocompression
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'PunchLine';
  GAMEEXE = 'Game.exe';

  PACOTE = 'app\data.l7c';

#include "dados.iss"

var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Progresso: TOutputProgressWizardPage;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + PACOTE);
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Punch Line.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Punch Line|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  Progresso := CreateOutputProgressPage('Aplicando a tradução', 'Aguarde, isso leva cerca de um minuto.');
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei o arquivo "app\data.l7c" na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

function Tamanho(F: String): Int64;
begin
  if not FileSize64(F, Result) then Result := -1;
end;

// SHA-1 de um trecho do arquivo ('?' se não der para ler)
function ShaTrecho(F: String; Pos, Qtd: Int64): String;
var
  E, S: TFileStream;
  T: String;
begin
  Result := '?';
  T := ExpandConstant('{tmp}\trecho.bin');
  try
    E := TFileStream.Create(F, fmOpenRead or fmShareDenyNone);
    try
      E.Seek(Pos, soFromBeginning);
      S := TFileStream.Create(T, fmCreate);
      try
        S.CopyFrom(E, Qtd, 1048576);
      finally
        S.Free;
      end;
    finally
      E.Free;
    end;
    Result := Lowercase(GetSHA1OfFile(T));
  except
    Result := '?';
  end;
  DeleteFile(T);
end;

// a tabela original (com o CRC de todos os arquivos do jogo) continua no lugar mesmo depois da tradução
function PacoteConhecido(F: String): Boolean;
begin
  Result := (Tamanho(F) >= TAM_ORIG) and (ShaTrecho(F, TAB_POS, TAB_TAM) = SHA_TAB);
end;

procedure GravaCabecalho(D: TFileStream; Cab: String);
var
  C: TFileStream;
begin
  C := TFileStream.Create(Cab, fmOpenRead or fmShareDenyNone);
  try
    D.Seek(0, soFromBeginning);
    D.CopyFrom(C, 64, 64);
  finally
    C.Free;
  end;
end;

// volta o pacote ao original: devolve o cabeçalho e corta o que a tradução acrescentou
function Restaura(F, CabOrig: String): Boolean;
var
  D: TFileStream;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      GravaCabecalho(D, CabOrig);
      D.Size := TAM_ORIG;
      Result := True;
    finally
      D.Free;
    end;
  except
    Log('Restaura: ' + GetExceptionMessage);
  end;
end;

function Aplica(F, Bin, CabPt: String): Boolean;
var
  D, B: TFileStream;
  Falta, Q: Int64;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      B := TFileStream.Create(Bin, fmOpenRead or fmShareDenyNone);
      try
        D.Size := TAM_ORIG;
        D.Seek(TAM_ORIG, soFromBeginning);
        Falta := TAM_PTBR - TAM_ORIG;
        while Falta > 0 do begin
          Q := 8388608;
          if Falta < Q then Q := Falta;
          D.CopyFrom(B, Q, 1048576);
          Falta := Falta - Q;
          Progresso.SetProgress((TAM_PTBR - TAM_ORIG - Falta) div 1048576, (TAM_PTBR - TAM_ORIG) div 1048576);
        end;
      finally
        B.Free;
      end;
      GravaCabecalho(D, CabPt);    // por último: só aqui o jogo passa a ler a tradução
      Result := True;
    finally
      D.Free;
    end;
  except
    Log('Aplica: ' + GetExceptionMessage);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  F, T: String;
  D: TFileStream;
begin
  Result := '';
  F := AddBackslash(WizardDirValue) + PACOTE;
  T := ExpandConstant('{tmp}\');
  Progresso.SetText('Conferindo a versão do jogo...', '');
  Progresso.SetProgress(0, 100);
  Progresso.Show;
  try
    // 1) confere tudo antes de mexer no jogo
    if not PacoteConhecido(F) then begin
      Result := 'O arquivo "' + PACOTE + '" não é da versão para a qual a tradução foi feita' +
                ' (o jogo pode ter sido atualizado ou ter outra modificação).' + #13#10#13#10 +
                'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
                ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
      exit;
    end;
    try
      D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
      D.Free;
    except
      Result := 'Não consegui abrir "' + PACOTE + '" para gravar. Feche o jogo e tente de novo. Nada foi alterado.';
      exit;
    end;
    Progresso.SetText('Descompactando a tradução...', 'Esta parte pode demorar um pouco.');
    try
      ExtractTemporaryFile('ptbr.bin');
      ExtractTemporaryFile('cabecalho_ptbr.bin');
      ExtractTemporaryFile('cabecalho_original.bin');
    except
      Result := 'Não foi possível descompactar a tradução (falta de espaço em disco?). Nada foi alterado.';
      exit;
    end;
    if Lowercase(GetSHA1OfFile(T + 'ptbr.bin')) <> SHA_BIN then begin
      Result := 'O instalador parece estar corrompido. Baixe de novo. Nada foi alterado.';
      exit;
    end;
    // 2) aplica; se falhar, volta ao original
    Progresso.SetText('Gravando a tradução no jogo...', F);
    if not Aplica(F, T + 'ptbr.bin', T + 'cabecalho_ptbr.bin') or (Tamanho(F) <> TAM_PTBR) then begin
      if Restaura(F, T + 'cabecalho_original.bin') then
        Result := 'Não foi possível gravar a tradução (falta de espaço em disco?). O jogo voltou ao original.'
      else
        Result := 'Não foi possível gravar a tradução. Na Steam, use "Verificar integridade dos arquivos" para restaurar o jogo.';
    end;
    DeleteFile(T + 'ptbr.bin');
  finally
    Progresso.Hide;
  end;
end;

// remonta os vídeos com as legendas em português (só lê e grava dentro da pasta do jogo)
procedure CurStepChanged(CurStep: TSetupStep);
var
  R: Integer;
  Ok: Boolean;
begin
  if CurStep <> ssPostInstall then exit;
  WizardForm.StatusLabel.Caption := 'Montando os vídeos com legendas em português...';
  WizardForm.FilenameLabel.Caption := '';
  repeat
    Ok := Exec(ExpandConstant('{tmp}\motor\MontaVideos.exe'),
               AddQuotes(ExpandConstant('{app}\app\_data\movie')) + ' ' + AddQuotes(ExpandConstant('{tmp}\videos')),
               '', SW_SHOW, ewWaitUntilTerminated, R) and (R = 0);
    CopyFile(ExpandConstant('{tmp}\videos\videos_log.txt'), ExpandConstant('{app}\PTBR_Traducao\videos_log.txt'), False);
    if Ok then break;
  until SuppressibleMsgBox('Os textos do jogo já estão em português, mas não consegui montar todos os vídeos.' + #13#10#13#10 +
          'Confira se o jogo está fechado e se há uns 6 GB livres no disco, e clique em Repetir. ' +
          'Se continuar, use "Verificar integridade dos arquivos" na Steam e execute este instalador de novo.' + #13#10#13#10 +
          'Se cancelar, os vídeos que faltaram ficam com a legenda em inglês.', mbError, MB_RETRYCANCEL, IDCANCEL) <> IDRETRY;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  F, Cab: String;
begin
  if CurUninstallStep <> usUninstall then exit;
  F := ExpandConstant('{app}\') + PACOTE;
  Cab := ExpandConstant('{app}\PTBR_Traducao\cabecalho_original.bin');
  // só mexe no pacote que esta tradução reconhece (a Steam pode ter atualizado o jogo)
  while FileExists(F) and FileExists(Cab) do begin
    if (Tamanho(F) = TAM_ORIG) and (ShaTrecho(F, 0, 64) = SHA_CAB_ORIG) then break;
    if ShaTrecho(F, TAB_POS, TAB_TAM) <> SHA_TAB then break;
    if Restaura(F, Cab) then break;
    if SuppressibleMsgBox('Não foi possível restaurar o arquivo do jogo (talvez ele esteja aberto).' + #13#10#13#10 +
              'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then break;
  end;
  SuppressibleMsgBox('Os textos e menus voltaram ao original.' + #13#10#13#10 +
    'As legendas dos vídeos continuam em português. Para voltar também os vídeos, use na Steam: ' +
    'botão direito no jogo > Propriedades > Arquivos instalados > Verificar integridade dos arquivos.', mbInformation, MB_OK, IDOK);
end;
