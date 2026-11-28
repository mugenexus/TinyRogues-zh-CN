$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $json = python -c 'import json; from kernel_tooltip_clarity import WEAPON_BONUS_FORMAT, LETHAL_LITERAL_EDIT; print(json.dumps([WEAPON_BONUS_FORMAT,LETHAL_LITERAL_EDIT[1]]))'
    if ($LASTEXITCODE -ne 0) { throw 'Unable to read tooltip formats' }
    $formats = $json | ConvertFrom-Json
    $culture = [Globalization.CultureInfo]::InvariantCulture
    foreach ($case in @(
        @(0.0, ''), @(1.0, '（额外+1）'), @(-1.0, '（额外-1）'),
        @(0.5, '（额外+0.5）'), @(-0.1, '（额外-0.1）'), @(0.00001, '')
    )) {
        $actual = [string]::Format($culture, $formats[0], $case[0])
        if ($actual -cne $case[1]) { throw "Unexpected weapon bonus display for $($case[0]): $actual" }
    }
    foreach ($case in @(@(0.01, '1%'), @(0.015, '1.5%'), @(0.02345, '2.35%'))) {
        $actual = [string]::Format($culture, $formats[1], $case[0])
        if (-not $actual.Contains('[['+$case[1]+']]') -or $actual.Contains('{0:')) {
            throw "Unexpected lethal bonus percentage for $($case[0]): $actual"
        }
    }
    Write-Output 'Tooltip formats passed: zero/positive/negative/fractional bonus levels and dynamic percentages.'
} finally { Pop-Location }
