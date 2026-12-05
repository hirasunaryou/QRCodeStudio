# Run on a disposable Windows CI runner with permission to set test firewall rules.
$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:RUNNER_TEMP ('配布テスト QR Studio ' + [guid]::NewGuid())
Expand-Archive QRCodeStudio-Windows-BAT.zip $dir
if (((Get-ChildItem -Force $dir).Name | Sort-Object) -join ',' -ne 'App,Start.bat') { throw 'Unexpected ZIP layout' }
if (Get-ChildItem $dir -Recurse -Filter '*.exe') { throw 'Unexpected executable in ZIP' }
$base = (Get-Command python.exe).Source
$expected = & $base -c "import sys;print(sys.version_info[:2])"
$venv = Join-Path $dir 'App/.venv/Scripts/python.exe'
$group = 'QR offline test ' + [guid]::NewGuid()
$env:PIP_INDEX_URL = 'http://127.0.0.1:9/simple'
$env:PIP_NO_CACHE_DIR = '1'
try {
    foreach ($exe in @($base,$venv)) {
        New-NetFirewallRule -DisplayName $group -Group $group -Direction Outbound -Program ([IO.Path]::GetFullPath($exe)) -Action Block | Out-Null
    }
    if (Test-Path $venv) { throw 'Existing environment before first launch' }
    foreach ($launch in 1..2) {
        & "$dir/Start.bat" --smoke-test
        if ($LASTEXITCODE) {
            if (Test-Path "$dir/App/smoke-error.txt") { Get-Content "$dir/App/smoke-error.txt" }
            throw "Offline launch $launch failed"
        }
        $pdf = "$dir/App/smoke-label.pdf"
        if ([Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($pdf),0,5) -ne '%PDF-') { throw 'Invalid PDF' }
        Remove-Item $pdf
    }
    if ((& $venv -c "import sys;print(sys.version_info[:2])") -ne $expected) { throw 'Wrong Python selected' }
    & $venv -m unittest -v
    if ($LASTEXITCODE) { throw 'Unit tests failed' }
    Remove-Item "$dir/App/.venv" -Recurse -Force
    $wheel = (Get-ChildItem "$dir/App/wheels/reportlab*.whl").FullName
    [IO.File]::AppendAllText($wheel, 'corrupt')
    & "$dir/Start.bat" --smoke-test
    if ($LASTEXITCODE -eq 0 -or (Test-Path "$dir/App/smoke-label.pdf")) { throw 'Accepted corrupt wheel' }
} finally {
    Remove-NetFirewallRule -Group $group
}
exit 0
