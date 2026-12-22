param([int]$Port=8011)
Set-Location $PSScriptRoot
$env:PYTHONPATH="src;E:/Moodify-Data/separator;E:/Moodify-Data/sepdeps"
$env:MOODIFY_CACHE="E:/Moodify-Data/analysis"
$env:MOODIFY_MODELS="data"
$checkpoint="E:/Moodify-Data/torch/hub/checkpoints/5c90dfd2-34c22ccb.th"
if(Test-Path $checkpoint){$env:MOODIFY_DEMUCS=$checkpoint}
$env:MOODIFY_LIBRARY="E:/Moodify-Data/library"
$env:OMP_NUM_THREADS="4"
$env:MKL_NUM_THREADS="4"
if(Test-Path data/Karissa_Hobbs_-_Lets_Go_Fishin.hq.ogg){$env:MOODIFY_SAMPLE="data/Karissa_Hobbs_-_Lets_Go_Fishin.hq.ogg"}
.venv/Scripts/python.exe -m uvicorn api.analysis:app --host 127.0.0.1 --port $Port

