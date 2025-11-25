# Helper PowerShell script to initialize a git repo and print push commands
git init
git add --all
git commit -m "Initial scaffold: trading-agent"
Write-Host "Local repo initialized and committed. To push to your GitHub, run the following (replace <remote-url>):"
Write-Host "git remote add origin <remote-url>"
Write-Host "git branch -M main"
Write-Host "git push -u origin main"
