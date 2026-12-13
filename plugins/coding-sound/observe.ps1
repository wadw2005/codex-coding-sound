param([int]$owner)
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$root=[Windows.Automation.AutomationElement]::RootElement
$wins=$root.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.Condition]::TrueCondition)
$el=$wins|Where-Object { (Get-Process -Id $_.Current.ProcessId -ErrorAction SilentlyContinue).ProcessName -match '^(codex|chatgpt)\z'}
$walker=[Windows.Automation.TreeWalker]::ControlViewWalker
$x=$null
$ts=[Windows.Automation.TreeScope]::Descendants
$byType=[Windows.Automation.AutomationElement]::ControlTypeProperty
$doccond=[Windows.Automation.PropertyCondition]::new($byType,[Windows.Automation.ControlType]::Document)
$textcond=[Windows.Automation.PropertyCondition]::new($byType,[Windows.Automation.ControlType]::Text)
$request=New-Object Windows.Automation.CacheRequest
$request.Add([Windows.Automation.AutomationElement]::NameProperty)
$request.Add([Windows.Automation.AutomationElement]::ClassNameProperty)
$old=-1
$lastRole=-1
$ready=$false
while(Get-Process -Id $owner -ErrorAction SilentlyContinue){
 Start-Sleep -Milliseconds 95
 try {
  if(!$x){
    foreach($win in $el){
      if($win.Current.ClassName -ne 'Chrome_WidgetWin_1'){continue}
      $doc=$win.FindFirst($ts,$doccond)
      if(!$doc){continue}
      $groups=$doc.FindAll($ts,[Windows.Automation.PropertyCondition]::new($byType,[Windows.Automation.ControlType]::Group))
      foreach($g in $groups){if($g.Current.ClassName -match 'thread-scroll-container'){$x=$win;break}}
      if($x){break}
    }
    if(!$x){continue}
  }
  $doc=$x.FindFirst($ts,$doccond)
  if(!$doc){$old=-1;continue}
  $token=$request.Activate()
  try{$a=$doc.FindAll($ts,$textcond)}finally{$token.Dispose()}
  $count=0;$roleId=0
  for($i=0;$i -lt $a.Count;$i++){
    $t=$a[$i].Cached
    $cls=$t.ClassName
    if($cls -match 'sr-only'){
      if($cls -match 'print:not-sr-only' -or $t.Name.Trim() -match '^(Assistant|ChatGPT|Codex)[:\uFF1A]?\z'){$roleId++;$count=0}
      continue
    }
    if($cls -match 'ProseMirror|line-|no-drag'){continue}
    if($roleId -gt 0 -and $t.Name.Length -gt 1){$count+=$t.Name.Length}
  }
  if(!$roleId){$x=$null;continue}
  if($count -ne $old -or $lastRole -ne $roleId){[Console]::WriteLine("sample $roleId $count")};if(!$ready){[Console]::WriteLine('ready');$ready=$true}
  if($old -ge 0 -and (($roleId -gt $lastRole -and $count -gt 0) -or ($roleId -eq $lastRole -and $count -gt $old+1))){[Console]::WriteLine('growth')}
  [Console]::Out.Flush()
  $old=$count;$lastRole=$roleId
 } catch {[Console]::WriteLine("sample retry");$x=$null;Start-Sleep -Milliseconds 300}
}
