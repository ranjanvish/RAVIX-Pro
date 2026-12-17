using System;using System.IO;using System.Net;using System.Text;using System.Web.Script.Serialization;using System.Collections.Generic;
namespace RAVIX {
 public static class VersionManager { public static string BaseDir=Path.GetFullPath(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"..","resources")); }
 public static class PremiereInstantSyncBridge {
  public static string ExecuteJsxSynchronously(string expression,string action,int unused,int timeout){
   var json=new JavaScriptSerializer{MaxJsonLength=int.MaxValue};
   var body=Encoding.UTF8.GetBytes(json.Serialize(new {command=action,script=expression}));
   var req=(HttpWebRequest)WebRequest.Create("http://127.0.0.1:17941/premiere_live_command");req.Method="POST";req.ContentType="application/json";req.Timeout=35000;
   using(var stream=req.GetRequestStream())stream.Write(body,0,body.Length);
   using(var resp=req.GetResponse())using(var reader=new StreamReader(resp.GetResponseStream()))return reader.ReadToEnd();
  }
 }
 class TimelineEntry {
  static int Main(){try{var j=new JavaScriptSerializer{MaxJsonLength=int.MaxValue};var args=j.Deserialize<Dictionary<string,object>>(Console.ReadLine());Console.WriteLine(j.Serialize(RavixPremiereTimelineWorkflow.Handle(args)));return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}
