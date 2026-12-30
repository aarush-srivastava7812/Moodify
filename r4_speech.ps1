param([string]$Folder="exchange4")
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies "System.Speech" -TypeDefinition @"
using System;
using System.Speech.Synthesis;
using System.IO;
using System.Globalization;
public static class ExchangeSpeech {
 public static void Create(string dir, string name, string text, int rate) {
  using (var voice = new SpeechSynthesizer())
  using (var marks = new StreamWriter(Path.Combine(dir,name+".tsv"))) {
   voice.SelectVoice("Microsoft Zira Desktop");
   voice.Rate=rate;
   voice.SpeakProgress += (sender,e) => marks.WriteLine(e.Text+"\t"+e.AudioPosition.TotalSeconds.ToString(CultureInfo.InvariantCulture));
   voice.SetOutputToWaveFile(Path.Combine(dir,name+".wav"));
   voice.Speak(text);
   voice.SetOutputToNull();
  }
 }
}
"@
$dir=New-Item -ItemType Directory -Path $Folder
[ExchangeSpeech]::Create($dir.FullName,"question","Did you send the blue letter?",0)
[ExchangeSpeech]::Create($dir.FullName,"answer","I did not send the blue letter.",-2)
