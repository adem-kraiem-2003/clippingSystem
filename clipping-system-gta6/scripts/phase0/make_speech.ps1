param(
    [Parameter(Mandatory = $true)][string]$Ssml,
    [Parameter(Mandatory = $true)][string]$Out,
    [Parameter(Mandatory = $true)][string]$Voice
)

Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $synth.SelectVoice($Voice)
    $synth.SetOutputToWaveFile($Out)
    $synth.SpeakSsml([System.IO.File]::ReadAllText($Ssml, [System.Text.Encoding]::UTF8))
}
finally {
    $synth.Dispose()
}
