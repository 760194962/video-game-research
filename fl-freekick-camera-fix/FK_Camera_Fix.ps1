# FL 任意球镜头修复
# 把 Data\dt18_all.cpk 里 constant_match.bin -> cameraInplay.o 偏移 36 的 int
#   0 = 踢出后镜头立刻切走（FL 默认）
#   2 = 踢出后镜头保持（PES21 默认）
# 用法: FK_Camera_Fix.ps1 [on|off|status] [-Cpk 路径]
param(
    [ValidateSet('on','off','status')][string]$Mode = 'on',
    [string]$Cpk = ''
)
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Cpk) { $Cpk = Join-Path $root 'Data\dt18_all.cpk' }
if (-not (Test-Path -LiteralPath $Cpk)) { Write-Host "找不到 $Cpk" -ForegroundColor Red; exit 1 }

function U32([byte[]]$b, [int]$o) { return [BitConverter]::ToUInt32($b, $o) }
function Find-Bytes([byte[]]$hay, [byte[]]$needle) {
    $first = $needle[0]
    for ($i = 0; $i -le $hay.Length - $needle.Length; $i++) {
        if ($hay[$i] -ne $first) { continue }
        $ok = $true
        for ($j = 1; $j -lt $needle.Length; $j++) { if ($hay[$i + $j] -ne $needle[$j]) { $ok = $false; break } }
        if ($ok) { return $i }
    }
    return -1
}

$data = [IO.File]::ReadAllBytes($Cpk)
$md5 = ([BitConverter]::ToString((New-Object Security.Cryptography.MD5CryptoServiceProvider).ComputeHash($data))).Replace('-','').ToLower()
Write-Host "文件: $Cpk"
Write-Host "MD5 : $md5"

# 1) 找模块名 cameraInplay.o
$name = [Text.Encoding]::ASCII.GetBytes("cameraInplay.o") + [byte[]](0)
$h = Find-Bytes $data $name
if ($h -lt 0) {
    Write-Host "这个玩法包里没有 cameraInplay.o（可能是 PES20/PES21 原版玩法，本来就不切镜头），不用改。" -ForegroundColor Yellow
    exit 0
}

# 2) 找模块表: [count][entry: nameOff, dataOff, size]...，偏移都相对表头
$target = -1
for ($base = $h - 1; $base -ge [Math]::Max(0, $h - 0x800); $base--) {
    $count = U32 $data $base
    if ($count -lt 1 -or $count -gt 200) { continue }
    $nameOff = $h - $base
    for ($k = 0; $k -lt $count; $k++) {
        $e = $base + 4 + 12 * $k
        if ($e + 12 -gt $h) { break }
        if ((U32 $data $e) -eq $nameOff -and (U32 $data ($e + 8)) -eq 0x50) {
            $t = $base + (U32 $data ($e + 4)) + 36
            if ($t + 4 -le $data.Length) { $target = $t }
            break
        }
    }
    if ($target -ge 0) { break }
}
if ($target -lt 0) { Write-Host "没找到 cameraInplay.o 的数据，不敢乱改，退出。" -ForegroundColor Red; exit 1 }

$cur = [BitConverter]::ToInt32($data, $target)
$state = switch ($cur) { 0 {'0 = 踢出后立刻切镜头（FL 默认）'} 2 {'2 = 踢出后保持镜头（已修复）'} default {"$cur = 未知值"} }
Write-Host ("位置: 0x{0:X}   当前值: {1}" -f $target, $state)

if ($Mode -eq 'status') { exit 0 }
if ($cur -ne 0 -and $cur -ne 2) { Write-Host "当前值不是 0 或 2，不敢乱改，退出。" -ForegroundColor Red; exit 1 }

$want = 2; if ($Mode -eq 'off') { $want = 0 }
if ($cur -eq $want) { Write-Host "已经是目标值，不用改。" -ForegroundColor Green; exit 0 }

# 3) 备份（每个不同的原文件只备份一次）
$bakDir = Join-Path $root '_backup_fkcam'
if (-not (Test-Path -LiteralPath $bakDir)) { New-Item -ItemType Directory -Path $bakDir | Out-Null }
$bak = Join-Path $bakDir ("dt18_all.cpk.{0}.bak" -f $md5.Substring(0,8))
if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $Cpk -Destination $bak; Write-Host "已备份到 $bak" }

# 4) 只写这 4 个字节
try {
    $fs = [IO.File]::Open($Cpk, 'Open', 'ReadWrite', 'None')
    $fs.Position = $target
    $bytes = [BitConverter]::GetBytes([int]$want)
    $fs.Write($bytes, 0, 4)
    $fs.Close()
} catch {
    Write-Host "写入失败（游戏或 Switcher 是不是正开着这个文件？）: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
if ($want -eq 2) { Write-Host "完成: 任意球镜头已改为保持（2）。回主菜单即生效。" -ForegroundColor Green }
else             { Write-Host "完成: 已还原为 FL 默认（0）。" -ForegroundColor Green }
