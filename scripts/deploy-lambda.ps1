param([string]$Profile = 'regza-controller', [string]$Region = 'us-west-2', [string]$FunctionName = 'regza-controller')
$ErrorActionPreference = 'Stop'
function Check-Native { if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE)" } }
$Root = Split-Path -Parent $PSScriptRoot
$Zip = Join-Path ([System.IO.Path]::GetTempPath()) ("regza-" + [guid]::NewGuid() + '.zip')
Push-Location $Root
try {
    python -m unittest discover -s tests -v
    Check-Native
    aws sts get-caller-identity --profile $Profile --region $Region --no-cli-pager
    Check-Native
    if ((Read-Host 'Confirm AWS account above; type DEPLOY to continue') -cne 'DEPLOY') { throw 'Deployment cancelled' }
    Compress-Archive -Path .\lambda\lambda_function.py -DestinationPath $Zip
    aws lambda update-function-code --function-name $FunctionName --zip-file "fileb://$Zip" --profile $Profile --region $Region --query '{Function:FunctionName,Status:LastUpdateStatus}' --no-cli-pager
    Check-Native
    aws lambda wait function-updated --function-name $FunctionName --profile $Profile --region $Region
    Check-Native
    aws lambda get-function-configuration --function-name $FunctionName --profile $Profile --region $Region --query '{Function:FunctionName,Status:LastUpdateStatus,Modified:LastModified}' --no-cli-pager
    Check-Native
} finally {
    Remove-Item $Zip -ErrorAction SilentlyContinue
    Pop-Location
}
