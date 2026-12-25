// Punch Line PT-BR (Flash21): remonta no PC do jogador os videos com legenda em portugues.
// uso: MontaVideos.exe <pasta movie> <pasta dados> [--calcula] [--so 12,16] [--fora <pasta saida>]
using System;using System.Collections.Generic;using System.Diagnostics;using System.Drawing;using System.Globalization;using System.IO;using System.Linq;using System.Security.Cryptography;using System.Text;using System.Threading;using System.Windows.Forms;
class Erro:Exception{public Erro(string m):base(m){}}
class Peca{public long pos;public int tam;public int ini;public int util;public int quadro=-1;}
class Bloco{public int a,b,q;public long lugar,pos,tam;public List<byte[]> novo;}
static class P{
 static string dados,filme,fora,ff;static bool calcula;static int feitos,total;static long qf,qt;static string erro;static readonly object tr=new object();static StringBuilder log=new StringBuilder();
 static int threads;
 static void Log(string s){lock(tr){log.AppendLine(s);}}
 static int Be(byte[] b,int p){return b[p]<<24|b[p+1]<<16|b[p+2]<<8|b[p+3];}
 static int Acha(byte[] d,int p,int c,int fim){for(;p+3<fim;p++)if(d[p]==0&&d[p+1]==0&&d[p+2]==1&&(c<0||d[p+3]==c))return p;return -1;}
 static void Le(Stream s,byte[] b,int n){int k=0;while(k<n){int r=s.Read(b,k,n-k);if(r<=0)throw new Erro("arquivo incompleto");k+=r;}}
 static List<Peca> Pecas(FileStream h,List<Peca> quadros,List<int> chave){
  var r=new List<Peca>();long n=h.Length,p=0;var c=new byte[32];var k=new byte[4];
  while(p+32<=n){h.Position=p;Le(h,c,32);int s=Be(c,4);if(s<=0)throw new Erro("formato inesperado");var x=new Peca{pos=p,tam=8+s,ini=8+c[9]};x.util=s-c[9]-(c[10]<<8|c[11]);
   if(c[0]=='@'&&c[1]=='S'&&c[2]=='F'&&c[3]=='V'&&(c[15]&3)==0){x.quadro=quadros.Count;h.Position=p+x.ini;Le(h,k,4);if(k[2]==1&&k[3]==0xb3)chave.Add(x.quadro);quadros.Add(x);}
   r.Add(x);p+=8+s;}
  return r;}
 static byte[] Quadro(FileStream h,Peca x){var b=new byte[x.util];h.Position=x.pos+x.ini;Le(h,b,x.util);return b;}
 static readonly int[] Z={0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63};
 // tabelas proprias: as originais sao finas demais e os contrastes fortes estouram o limite (255) do MPEG-1
 static int Mz(int t,int k){int s=k/8+k%8;return t==0&&k==0?8:s<=2?16:s<=4?12:8;}
 static void Tabela(byte[] c){int p=94;for(int t=0;t<2;t++){if((c[p>>3]>>(7-(p&7))&1)!=1)throw new Erro("cabecalho sem tabela");p++;for(int i=0;i<64;i++)for(int v=Mz(t,Z[i]),j=7;j>=0;j--,p++){int m=1<<(7-(p&7));if((v>>j&1)==1)c[p>>3]|=(byte)m;else c[p>>3]&=(byte)~m;}}}
 static long Alinha(int n){return 32+(n+31L)/32*32;}
 static int[] QS={4,5,6,7,8,9,10,12,14,17,20,25,31};
 static List<byte[]> Separa(byte[] d){var r=new List<byte[]>();int ini=0,p=0;bool viu=false;
  while((p=Acha(d,p,-1,d.Length))>=0){int c=d[p+3];if(viu&&(c==0xb3||c==0xb8||c==0||c==0xb7)){r.Add(Sub(d,ini,p));ini=p;viu=false;}if(c==0)viu=true;p+=4;}
  if(viu)r.Add(Sub(d,ini,d.Length));return r;}
 static byte[] Sub(byte[] d,int a,int b){var r=new byte[b-a];Buffer.BlockCopy(d,a,r,0,b-a);return r;}
 static void Codifica(string raw,string nome,List<Bloco> B,int[] ini,string tmp,Action<int,List<byte[]>> mede){bool todas=mede!=null;string mi=string.Join(",",Enumerable.Range(0,64).Select(k=>Mz(0,k))),mp=string.Join(",",Enumerable.Range(0,64).Select(k=>Mz(1,k)));
  var qs=todas?QS.ToList():B.Select(x=>x.q).Distinct().OrderBy(x=>x).ToList();var ci=CultureInfo.InvariantCulture;var g=new StringBuilder();
  g.Append("[0:v]setpts=N/(24000/1001)/TB,format=yuv420p,split[a][b];[b]crop=1920:304:0:760[c];[1:v]setpts=N/(24000/1001)/TB[x];[2:v]setpts=N/(24000/1001)/TB[y];[c][x][y]maskedmerge[d];[a][d]overlay=0:760:shortest=1,split="+qs.Count);
  foreach(var q in qs)g.Append("[s"+q+"]");
  var arg=new StringBuilder("-v error -nostdin -y -threads "+threads+" -f mpegvideo -framerate 24000/1001 -i \""+raw+"\" -i \""+Path.Combine(dados,nome+"_cor.mkv")+"\" -i \""+Path.Combine(dados,nome+"_mas.mkv")+"\" -/filter_complex \""+tmp+".flt\"");
  foreach(var q in qs){var l=new List<string>();var kf=new List<string>();int n=0,de=0,fi=-1;for(int i=0;i<B.Count;i++)if(todas||B[i].q==q){if(fi==ini[i])fi=ini[i+1];else{if(fi>de)l.Add("between(n\\,"+de+"\\,"+(fi-1)+")");de=ini[i];fi=ini[i+1];}kf.Add(n==0?"0":((n-.3)*1001/24000).ToString("0.00000",ci));n+=B[i].b-B[i].a;}
   if(fi>de)l.Add("between(n\\,"+de+"\\,"+(fi-1)+")");g.Append(";[s"+q+"]select="+Soma(l,0,l.Count)+",setpts=N/(24000/1001)/TB[o"+q+"]");
   File.WriteAllText(tmp+".k"+q,string.Join(",",kf));
   arg.Append(" -map [o"+q+"] -an -c:v mpeg1video -threads "+threads+" -r 24000/1001 -pix_fmt yuv420p -bf 2 -g 60 -flags +cgop -sc_threshold 1000000000 -/force_key_frames \""+tmp+".k"+q+"\" -intra_matrix "+mi+" -inter_matrix "+mp+" -qscale:v "+q+" -f mpeg1video \""+tmp+".q"+q+"\"");}
  File.WriteAllText(tmp+".flt",g.ToString());
  var si=new ProcessStartInfo(ff,arg.ToString()){UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true};
  using(var p=Process.Start(si)){try{p.PriorityClass=ProcessPriorityClass.BelowNormal;}catch{}string e=p.StandardError.ReadToEnd();p.WaitForExit();if(p.ExitCode!=0)throw new Erro("ffmpeg: "+(e.Length>600?e.Substring(0,600):e));}
  foreach(var q in qs){var L=Separa(File.ReadAllBytes(tmp+".q"+q));File.Delete(tmp+".q"+q);File.Delete(tmp+".k"+q);
   if(todas){if(L.Count!=ini[B.Count])throw new Erro("quadros a menos");mede(q,L);L=null;GC.Collect();continue;}
   int n=0;foreach(var b in B)if(b.q==q){int t=b.b-b.a;if(n+t>L.Count)throw new Erro("quadros a menos na qualidade "+q);b.novo=L.GetRange(n,t);n+=t;if(b.novo[0][3]!=0xb3)throw new Erro("bloco fora do lugar");}if(n!=L.Count)throw new Erro("quadros a mais");}
  File.Delete(tmp+".flt");}
 static string Soma(List<string> l,int a,int b){return b-a==1?l[a]:"("+Soma(l,a,(a+b)/2)+"+"+Soma(l,(a+b)/2,b)+")";} // em arvore: o ffmpeg limita a profundidade
 static long Mede(List<byte[]> L,int n,int k,int cab){long s=0;for(int j=0;j<k;j++){int t=L[n+j].Length;if(j==0){if(L[n][3]!=0xb3)throw new Erro("bloco fora do lugar");t+=cab-Acha(L[n],0,0xb8,t);}s+=Alinha(t);}return s;}
 static void Video(string nome){
  string f=Path.Combine(filme,"anim_"+nome+".usm"),meta=Path.Combine(dados,nome+".txt"),tmp=Path.Combine(fora??filme,"ptbr_"+nome);
  var M=File.ReadAllLines(meta).Where(l=>l.Trim()!="").ToList();string sha=null;if(M[0].StartsWith("sha1 ")){sha=M[0].Substring(5).Trim();M.RemoveAt(0);}
  var B=M.Select(l=>l.Split(' ')).Select(c=>new Bloco{a=int.Parse(c[0]),b=int.Parse(c[1]),q=c.Length>2?int.Parse(c[2]):8}).ToList();
  int nq=B.Sum(x=>x.b-x.a);string raw=tmp+".raw",novo=tmp+".novo";
  try{using(var h=new FileStream(f,FileMode.Open,FileAccess.Read,FileShare.Read,1<<16)){
   var Q=new List<Peca>();var K=new List<int>();var R=Pecas(h,Q,K);K.Add(Q.Count);
   byte[] marca=Encoding.ASCII.GetBytes("IDCPREC\0"),cab0=null;string hs;var cabs=new List<byte[]>();
   using(var sh=SHA1.Create()){using(var o=new FileStream(raw,FileMode.Create,FileAccess.Write,FileShare.None,1<<20)){
    foreach(var b in B){if(b.b>Q.Count||!K.Contains(b.a)||!K.Contains(b.b))throw new Erro("video diferente do esperado");b.lugar=0;b.pos=Q[b.a].pos;
     for(int i=b.a;i<b.b;i++){var d=Quadro(h,Q[i]);sh.TransformBlock(d,0,d.Length,null,0);o.Write(d,0,d.Length);
      if(i==b.a){int g=Acha(d,0,0xb8,d.Length);var c=Sub(d,0,g);if(cab0==null)cab0=c;c=(byte[])c.Clone();int m=-1;for(int j=0;j+marca.Length+16<=c.Length;j++){int z=0;while(z<marca.Length&&c[j+z]==marca[z])z++;if(z==marca.Length){m=j+z;break;}}
       if(m<0)throw new Erro("cabecalho inesperado");if(c[m+15]=='0'){Log(nome+" ja estava em portugues");return;}if(c[m+15]!='3')throw new Erro("cabecalho inesperado");c[m+15]=(byte)'0';Tabela(c);cabs.Add(c);}}}}
    sh.TransformFinalBlock(new byte[0],0,0);hs=BitConverter.ToString(sh.Hash).Replace("-","").ToLower();}
   if(sha!=null&&sha!=hs)throw new Erro("o video nao e o original da Steam");
   var ini=new int[B.Count+1];for(int i=0;i<B.Count;i++){ini[i+1]=ini[i]+B[i].b-B[i].a;for(int j=B[i].a;j<B[i].b;j++)B[i].lugar+=Q[j].tam;}
   // corridas de blocos vizinhos dividem o espaco
   var C=new List<int[]>();for(int i=0;i<B.Count;){int j=i+1;while(j<B.Count&&B[j].a==B[j-1].b)j++;C.Add(new[]{i,j});i=j;}
   if(calcula){var tm=new long[B.Count,QS.Length];Codifica(raw,nome,B,ini,tmp,(q,L)=>{int k=Array.IndexOf(QS,q);for(int i=0;i<B.Count;i++)tm[i,k]=Mede(L,ini[i],B[i].b-B[i].a,cabs[i].Length);});
    foreach(var c in C){long tem=Enumerable.Range(c[0],c[1]-c[0]).Sum(i=>B[i].lugar)*995/1000;var nv=new int[B.Count];var fixo=new bool[B.Count];long us=0;for(int i=c[0];i<c[1];i++){nv[i]=QS.Length-1;us+=tm[i,nv[i]];}
     if(us>tem)throw new Erro("trecho "+B[c[0]].a+"-"+B[c[1]-1].b+" nao cabe: "+us+" em "+tem);
     while(true){int m=-1;for(int i=c[0];i<c[1];i++)if(!fixo[i]&&nv[i]>0&&(m<0||nv[i]>nv[m]))m=i;if(m<0)break;long x=us-tm[m,nv[m]]+tm[m,nv[m]-1];if(x<=tem){us=x;nv[m]--;}else fixo[m]=true;}
     for(int i=c[0];i<c[1];i++)B[i].q=QS[nv[i]];int pior=Enumerable.Range(c[0],c[1]-c[0]).Max(i=>B[i].q);if(pior>14)Log(nome+" trecho "+B[c[0]].a+"-"+B[c[1]-1].b+" qualidade "+pior);}}
   for(int volta=0;;volta++){Codifica(raw,nome,B,ini,tmp,null);bool tudo=true;for(int i=0;i<B.Count;i++)B[i].tam=Mede(B[i].novo,0,B[i].novo.Count,cabs[i].Length);
    foreach(var c in C){var R1=Enumerable.Range(c[0],c[1]-c[0]);if(R1.Sum(i=>B[i].tam)>R1.Sum(i=>B[i].lugar)){tudo=false;int m=R1.OrderByDescending(i=>B[i].q>=31?0:B[i].tam).First();if(B[m].q>=31)throw new Erro("trecho nao cabe");B[m].q++;}}
    if(tudo)break;if(volta>12)throw new Erro("nao fechou o tamanho");}
   File.Delete(raw);GC.Collect();
   // enderecos em bytes de video: cada bloco fica o mais perto possivel do lugar original
   foreach(var c in C){long org=0,x=0,resto=Enumerable.Range(c[0],c[1]-c[0]).Sum(i=>B[i].tam),fim=Enumerable.Range(c[0],c[1]-c[0]).Sum(i=>B[i].lugar);for(int i=c[0];i<c[1];i++){org+=B[i].lugar;x+=B[i].tam;resto-=B[i].tam;long prox=Math.Max(x,Math.Min(org,fim-resto));if(i==c[1]-1)prox=fim;B[i].lugar=B[i].tam+prox-x;x=prox;}}
   if(calcula){File.WriteAllLines(meta,new[]{"sha1 "+hs}.Concat(B.Select(b=>b.a+" "+b.b+" "+b.q)));}
   var troca=new Dictionary<int,byte[]>();
   for(int i=0;i<B.Count;i++){var b=B[i];long usado=0;var L=new List<byte[]>();for(int j=0;j<b.novo.Count;j++){var d=b.novo[j];if(j==0){int g=Acha(d,0,0xb8,d.Length);var c=cabs[i];var e=new byte[c.Length+d.Length-g];Buffer.BlockCopy(c,0,e,0,c.Length);Buffer.BlockCopy(d,g,e,c.Length,d.Length-g);d=e;}L.Add(d);usado+=Alinha(d.Length);}
    for(int j=0;j<L.Count;j++){int util=L[j].Length+(j==L.Count-1?(int)(b.lugar-usado):0),pad=(32-util%32)%32;var x=new byte[32+util+pad];h.Position=Q[b.a+j].pos;Le(h,x,32);if(x[9]!=24)throw new Erro("cabecalho inesperado");
     int s=24+util+pad;x[4]=(byte)(s>>24);x[5]=(byte)(s>>16);x[6]=(byte)(s>>8);x[7]=(byte)s;x[10]=(byte)(pad>>8);x[11]=(byte)pad;Buffer.BlockCopy(L[j],0,x,32,L[j].Length);troca[b.a+j]=x;}b.novo=null;}
   Peca tb=null;byte[] tab=null;foreach(var x in R.Take(40)){var y0=new byte[x.tam];h.Position=x.pos;Le(h,y0,x.tam);if(y0[1]=='S'&&y0[3]=='V'&&(y0[15]&3)==3&&Encoding.ASCII.GetString(y0).Contains("VIDEO_SEEKINFO")){tb=x;tab=y0;break;}}
   if(tab==null)throw new Erro("tabela de busca nao encontrada");int lin=32+8+Be(tab,32+8);
   for(int i=0;i+1<K.Count;i++){int z=lin+12*i;long ps=(long)(uint)Be(tab,z)<<32|(uint)Be(tab,z+4);if(ps!=Q[K[i]].pos||Be(tab,z+8)!=K[i])throw new Erro("tabela de busca inesperada");}
   var onde=new Dictionary<int,long>();{long ps=0;byte[] y;foreach(var x in R){if(x.quadro>=0)onde[x.quadro]=ps;ps+=x.quadro>=0&&troca.TryGetValue(x.quadro,out y)?y.Length:x.tam;}}
   for(int i=0;i+1<K.Count;i++){int z=lin+12*i;long ps=onde[K[i]];for(int j=0;j<8;j++)tab[z+j]=(byte)(ps>>(56-8*j));}
   using(var o=new FileStream(novo,FileMode.Create,FileAccess.Write,FileShare.None,1<<20)){byte[] y;var bf=new byte[1<<20];
    foreach(var x in R){if(x.quadro>=0&&troca.TryGetValue(x.quadro,out y))o.Write(y,0,y.Length);else if(x==tb)o.Write(tab,0,tab.Length);else{if(bf.Length<x.tam)bf=new byte[x.tam];h.Position=x.pos;Le(h,bf,x.tam);o.Write(bf,0,x.tam);}}
    long fim=R[R.Count-1].pos+R[R.Count-1].tam;h.Position=fim;int r;while((r=h.Read(bf,0,bf.Length))>0)o.Write(bf,0,r);if(o.Length!=h.Length)throw new Erro("tamanho final diferente");}
  }
  using(var h=new FileStream(novo,FileMode.Open,FileAccess.Read)){var Q=new List<Peca>();var K=new List<int>();Pecas(h,Q,K);var tk=new HashSet<int>(K);if(!B.All(b=>tk.Contains(b.a)))throw new Erro("conferencia falhou");}
  string alvo=fora==null?f:Path.Combine(fora,"anim_"+nome+".usm");
  if(File.Exists(alvo)){File.SetAttributes(alvo,FileAttributes.Normal);File.Delete(alvo);}File.Move(novo,alvo);
  Log(nome+" ok "+B.Count+" blocos, "+nq+" quadros, q "+B.Min(b=>b.q)+"-"+B.Max(b=>b.q));}
  finally{foreach(var x in Directory.GetFiles(fora??filme,"ptbr_"+nome+".*"))try{File.Delete(x);}catch{}lock(tr){feitos++;qf+=nq;}}}
 [STAThread] static int Main(string[] a){
  filme=a[0].TrimEnd('"','\\');dados=a[1].TrimEnd('"','\\');ff=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"ffmpeg.exe");HashSet<string> so=null;
  for(int i=2;i<a.Length;i++){if(a[i]=="--calcula")calcula=true;if(a[i]=="--so")so=new HashSet<string>(a[++i].Split(','));if(a[i]=="--fora")fora=a[++i];if(a[i]=="--ffmpeg")ff=a[++i];}
  string arqlog=Path.Combine(fora??dados,"videos_log.txt");
  var N=Directory.GetFiles(dados,"???.txt").Select(Path.GetFileNameWithoutExtension).Where(x=>so==null||so.Contains(x)).ToList();
  var pesos=N.ToDictionary(x=>x,x=>File.ReadAllLines(Path.Combine(dados,x+".txt")).Where(l=>l.Length>0&&char.IsDigit(l[0])).Sum(l=>{var c=l.Split(' ');return long.Parse(c[1])-long.Parse(c[0]);}));
  N=N.OrderByDescending(x=>pesos[x]).ToList();total=N.Count;qt=pesos.Values.Sum();
  double gb=new Microsoft.VisualBasic.Devices.ComputerInfo().TotalPhysicalMemory/1073741824.0;int par=Math.Max(1,Math.Min(4,Math.Min(Environment.ProcessorCount/4,(int)Math.Round(gb/5))));threads=Math.Max(2,Environment.ProcessorCount/par);var fila=new Queue<string>(N);var t0=DateTime.Now;
  var T=Enumerable.Range(0,par).Select(_=>new Thread(()=>{while(true){string x;lock(tr){if(erro!=null||fila.Count==0)return;x=fila.Dequeue();}try{Video(x);}catch(Exception e){lock(tr){if(erro==null)erro="Vídeo "+x+": "+e.Message;}Log(x+" ERRO "+e);}}})).ToList();
  foreach(var t in T){t.IsBackground=true;t.Start();}
  Application.EnableVisualStyles();var w=new Form{Text="Punch Line PT-BR",ClientSize=new Size(460,110),FormBorderStyle=FormBorderStyle.FixedDialog,StartPosition=FormStartPosition.CenterScreen,ControlBox=false,TopMost=true};
  try{w.Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);}catch{}
  var lb=new Label{Left=16,Top=14,Width=430,Height=40,Text="Montando os vídeos com legendas em português...\nIsso leva alguns minutos."};var pb=new ProgressBar{Left=16,Top=62,Width=428,Height=24,Maximum=1000};w.Controls.Add(lb);w.Controls.Add(pb);
  var tm=new System.Windows.Forms.Timer{Interval=400};tm.Tick+=(s,e)=>{lock(tr){pb.Value=(int)Math.Min(1000,1000*qf/Math.Max(1,qt));lb.Text="Montando os vídeos com legendas em português...\n"+feitos+" de "+total+" prontos";}if(T.All(t=>!t.IsAlive)){tm.Stop();w.Close();}};tm.Start();
  Application.Run(w);foreach(var t in T)t.Join();
  Log("tempo "+(int)(DateTime.Now-t0).TotalSeconds+" s");try{File.WriteAllText(arqlog,log.ToString());}catch{}
  return erro==null?0:1;}
}
