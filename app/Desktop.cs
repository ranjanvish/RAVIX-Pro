using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;
[assembly:System.Reflection.AssemblyVersion("0.2.13")]
[assembly:System.Reflection.AssemblyFileVersion("0.2.13")]
class Desktop {
 [STAThread] static void Main(){
  Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
  string root=AppDomain.CurrentDomain.BaseDirectory;
  string state=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"RAVIX Pro");Directory.CreateDirectory(state);
  try {using(var child=Start(root,"app\\service.py","")){if(!child.WaitForExit(15000)||child.ExitCode!=0)throw new Exception("Backend startup failed. Check "+Path.Combine(state,"backend.log"));}}
  catch(Exception error){MessageBox.Show(error.Message,"RAVIX Pro");return;}
  var form=new Form{Text="RAVIX Pro",Width=1400,Height=930,MinimumSize=new System.Drawing.Size(1000,700),StartPosition=FormStartPosition.CenterScreen,BackColor=System.Drawing.Color.FromArgb(245,248,245)};
  form.Icon=new System.Drawing.Icon(Path.Combine(root,"assets","ravix-pro.ico"));
  var view=new WebView2{Dock=DockStyle.Fill};form.Controls.Add(view);
  form.Shown+=async(s,e)=>{try{var env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(state,"WebView2"));await view.EnsureCoreWebView2Async(env);view.Source=new Uri("http://127.0.0.1:17941");}catch(Exception ex){MessageBox.Show(ex.Message,"RAVIX Pro");}};
  Application.Run(form);
 }
 static Process Start(string root,string file,string args){
  var p=new ProcessStartInfo(Path.Combine(root,"runtime\\python.exe"),"\""+Path.Combine(root,file)+"\" "+args){UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=root};
  return Process.Start(p);
 }
}
