$exts = @('*.py','*.toml','*.json','*.rs','*.ts','*.tsx','*.html','*.css','*.md','*.yml','*.yaml','*.sql','*.txt','*.ass','*.sh','*.ps1','*.bat')

Get-ChildItem -Path . -Recurse -Include $exts -File -ErrorAction SilentlyContinue |
  Where-Object { $_.FullName -notmatch '\\node_modules\\|\\target\\|\\.venv\\|\\dist\\|\\.git\\' } |
  ForEach-Object {
    $bytes = [System.IO.File]::ReadAllBytes($_.FullName)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
      [System.IO.File]::WriteAllBytes($_.FullName, $bytes[3..($bytes.Length-1)])
      Write-Host "stripped BOM: $($_.FullName)"
    }
  }
Write-Host "Done." -ForegroundColor Green