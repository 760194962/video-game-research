# 紅忍 血河の舞 (PS2, SLPM-65945) 断肢解锁 + 镜头补丁
# 把 ISO 拖到 RedNinja_Patch.bat 上即可。原文件不会改动，会在旁边生成一个新的 ISO。
#   日版原盘：恢复断肢（127 号断首动作换成美版）、镜头左右反转
#   aikika 汉化版：恢复断肢（同上），并在暂停菜单「操作」里加「左右反转」「镜头灵敏度」
param([string]$Iso = '', [string]$Out = '')
$ErrorActionPreference = 'Stop'
function Die([string]$m) { Write-Host $m -ForegroundColor Red; exit 1 }

# 地址, 原值, 新值（EE 地址；文件偏移 = 地址 - 0xFF000）
$Common = @(
    ,@(0x23B330, '1440003B', '00000000')   # 能不能切断：去掉「德版/日版不能」的判断
    ,@(0x23A084, '14500012', '10000012')   # 断首动作候选用海外版的 117 / 118 / 127
)
$JpOnly = @(
    ,@(0x16F2A0, '3C013851', '3C01B851')   # 第三人称左右反转
)
$ZhOnly = @(
    ,@(0x3C0878, '24020001', '24020003')
    ,@(0x3C08A0, '28430002', '28430004')
    ,@(0x3C0974, '1462001A', '080D9BDC')
    ,@(0x3C0A4C, '3C060068', '3C060036')
    ,@(0x3C0A54, '24C6E3B0', '24C66DB0')
    ,@(0x3C1118, '44806000', '080D9C2A')
    ,@(0x3C111C, '24040001', '00000000')
    ,@(0x16E728, '8FA30050', '080D9C49')
    ,@(0x16F2A0, '3C013851', '080D9C55')
    ,@(0x16F2A4, '3421B717', '00000000')
    ,@(0x3C0988, '8C850D34', '90850D34')
    ,@(0x3C09CC, '8C430D34', '90430D34')
    ,@(0x3C0F6C, '8C430D34', '90430D34')
    ,@(0x16E71C, '8C430D34', '90430D34')
    ,@(0x16FFCC, '8C620D34', '90620D34')
    ,@(0x3C099C, 'AC830D34', 'A0830D34')
    ,@(0x3C09C0, 'AC400D34', 'A0400D34')
)
# 放进没用到的调试页 MODEL TEST 的代码，源码见 tools/source.py
$MenuAddr = 0x366DA0; $MenuOld = '7974d9a765c8b048f13d185ef543174f'; $Menu = @'
CADgAwAAAAAAAAAAAAAAAAAAcEEAACVDAAAAAAAAAAAAAAxCAABXQwAAAAAAAAAAAAAMQgCAhEMAAAAAAAAAAAAASEIAgJ1DAAAAAAAAAADNzMw+MzMzPwAA
gD8zM7M/ZmbmPwAAAAAAAAAAAAAAAAAAoEMAAIBCAAC2QwAAqEIAAIdDAAAoQwAAAEMAAGJDAAAAQwAAh0MAAKBDAADAQgAA0EMAAKhCAACgQwAAtEIAAEBD
AADsQgAANEMAAKBDAABwQgAAAEMAAPBCAACWQwAAh0MAAAAAAAAAAAAAAAAAAHBCAADAQgAA8EIAAJZDAACHQwAAAAAAAAAAAAAAAAAAoEMAAABDAACsQwAA
mUMAAKBDAAC4QwAAAEMAAMRDAAClQwAAoEMAAKxDAAAAQwAAuEMAAJlDAACgQwAAuEMAAABDAADEQwAApUMAAKBDAADQQwAAAEMAANxDAACZQwAAoEMAANxD
AAAAQwAA6EMAAKVDAACgQwAArEMAAABDAAC4QwAAmUMAAKBDAADEQwAAAEMAANBDAAClQwAAoEMAAKBDAAAAQwAArEMAAJlDAACgQwAAxEMAAABDAADQQwAA
pUMAAKBDAAAAAAAAAAABAAEkAwBhFAAAAABfAg8IAAAAAAIREAAlEFAADABCMBkAQBAAcAQ8+D+EjAIAASQFAGEUAAAAADUNg5ABAGM4DgAAEDUNg6A2DYOA
BABCMAYAQBAAAAAA//9hKAoAIBT//2MkBQAAEDYNg6ACAGEoBQAgEAEAYyQ2DYOgJSAAAPhoBAwBAAUkeAIPCAAAAAAloOADAAAAxgQAAcYIAALGDAADxhAA
BMYAQgE8ACiBRIAAoOeEAKHniACi54AJBUaMAKbnkACj55QApOeBEQBGgDEDRpgApueAIQVGnACm54A/ATygAKGvpAChr6gAoa+wAKGvtACgrwEAASS4AKGv
UAABPNQRIYysAKGvGABkjoAApSeQAKYnoACnJ4IxDwwlQAAA//8xJtr/IB4UABAmCACAAgAAAAA2ABA8EG4QJgCcDQwEABEkAHACPPg/Qow1DUOQNgAQPGBu
ECYDAGAQAAAAADYAEDyAbhAmAJwNDAEAESQAcAI8+D9CjDYNQ4ACAGMkQBEDAMAYAwAhGGIANgAQPKBuECYhgAMCAJwNDAIAESQAYIBEAQAEJEgEDwgAAAAA
AHADPPg/Y4w2DWOAgBgDADYAATwhCCMA+G0gxEKtAEaCtQBGUACjj8y5BQgAAAAAAHABPPg/IYw1DSGQAgAgEFG4ATxROAE8F7chNABggUSrvAUIAAAAAA==
'@
# 断首动作 en00_m127：日版 -> 美版的差异（重复的 u16 偏移、u16 长度、u16 新数据长度、新数据；zlib 压缩）
$MotOld = '8eb4e212aacca7d393bb5e17eff50be3'; $MotNew = 'a947f5467585398058a9d7a585b0093c'; $Mot = @'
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
PySbRSc=
'@
# 加了新字的菜单文字贴图（在 aikika 汉化版的 text.qtx 上补字，zlib 压缩）
$TexOld = 'ac45fc49c5b3153abec0cd05bc42901d'; $Tex = @'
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
'@

if (-not $Iso) { Die '用法：把游戏 ISO 拖到 RedNinja_Patch.bat 上。' }
if (-not (Test-Path -LiteralPath $Iso)) { Die "找不到文件：$Iso" }
$Iso = (Resolve-Path -LiteralPath $Iso).ProviderPath
if (-not $Out) {
    $Out = Join-Path ([IO.Path]::GetDirectoryName($Iso)) ([IO.Path]::GetFileNameWithoutExtension($Iso) + ' (Patched).iso')
}
if (Test-Path -LiteralPath $Out) { Die "已经存在，请先移走：$Out" }

$script:fs = [IO.File]::Open($Iso, 'Open', 'Read', 'Read')
function Get-Bytes([long]$pos, [int]$n) {
    $b = New-Object byte[] $n
    [void]$script:fs.Seek($pos, 'Begin')
    $got = 0
    while ($got -lt $n) {
        $k = $script:fs.Read($b, $got, $n - $got)
        if ($k -le 0) { Die 'ISO 不完整。' }
        $got += $k
    }
    return ,$b
}
function Md5([byte[]]$b) {
    $h = [Security.Cryptography.MD5]::Create()
    return ([BitConverter]::ToString($h.ComputeHash($b))).Replace('-', '').ToLower()
}
function From-Hex([string]$s) { return ,[BitConverter]::GetBytes([Convert]::ToUInt32($s, 16)) }

# ISO9660 根目录
if ($script:fs.Length -lt 40960) { Die '这不是 PS2 光盘镜像。' }
$pvd = Get-Bytes (16 * 2048) 2048
if ([Text.Encoding]::ASCII.GetString($pvd, 1, 5) -ne 'CD001') { Die '这不是 PS2 光盘镜像（要用 .iso，不支持压缩格式）。' }
$size = [BitConverter]::ToInt32($pvd, 166)
$dir = Get-Bytes ([long][BitConverter]::ToUInt32($pvd, 158) * 2048) $size
$files = @{}
$i = 0
while ($i -lt $size) {
    $len = $dir[$i]
    if ($len -eq 0) { $i = ([Math]::Floor($i / 2048) + 1) * 2048; continue }
    $name = [Text.Encoding]::ASCII.GetString($dir, $i + 33, $dir[$i + 32]).Split(';')[0]
    $files[$name] = @(([long][BitConverter]::ToUInt32($dir, $i + 2) * 2048), [BitConverter]::ToUInt32($dir, $i + 10))
    $i += $len
}
if (-not $files.ContainsKey('SLPM_659.45') -or -not $files.ContainsKey('RES.RBB')) { Die '这不是 紅忍 血河の舞 日版 (SLPM-65945)。' }
$elf = $files['SLPM_659.45'][0]
$rbb = $files['RES.RBB'][0]

# RES.RBB 第 45 项 = text.qtx
$h = Get-Bytes $rbb 0x40000
$p = -1
for ($i = 0; $i -lt 4096; $i++) {
    if ($h[$i] -eq 0x53 -and [Text.Encoding]::ASCII.GetString($h, $i, 6) -eq 'SBRIDX') { $p = $i; break }
}
if ($p -lt 0) { Die 'RES.RBB 格式不对。' }
$entry = $rbb + $p + 10 + 8 * 45
$q = $p + 10 + [BitConverter]::ToInt32($h, $p + 6)
$q += 8 + [BitConverter]::ToInt32($h, $q + 4)
$q += 8 + [BitConverter]::ToInt32($h, $q + 4)
$data = $rbb + [long][Math]::Ceiling($q / 2048) * 2048
$texPos = $data + [BitConverter]::ToUInt32($h, $p + 10 + 8 * 45)
$texLen = [int]([BitConverter]::ToUInt32($h, $p + 14 + 8 * 45) -band 0x7FFFFFFF)
function Expand([byte[]]$b) {
    $zs = New-Object IO.MemoryStream (,$b)
    [void]$zs.Seek(2, 'Begin')
    $ms = New-Object IO.MemoryStream
    (New-Object IO.Compression.DeflateStream ($zs, [IO.Compression.CompressionMode]::Decompress)).CopyTo($ms)
    return ,$ms.ToArray()
}
$isZh = $false
try {
    $isZh = (Md5 (Expand (Get-Bytes $texPos $texLen))) -eq $TexOld
} catch { }

# 全部核对完才开始写
$writes = New-Object Collections.ArrayList
function Add-Words($table) {
    foreach ($w in $table) {
        $pos = $elf + $w[0] - 0xFF000
        $cur = '{0:X8}' -f [BitConverter]::ToUInt32((Get-Bytes $pos 4), 0)
        if ($cur -ne $w[1]) { Die ('0x{0:X6} 是 {1}，应该是 {2}。可能已经打过补丁，或者版本不同。' -f $w[0], $cur, $w[1]) }
        [void]$writes.Add(@($pos, (From-Hex $w[2])))
    }
}
function Add-Block([int]$addr, [string]$old, [string]$b64) {
    $b = [Convert]::FromBase64String($b64)
    $pos = $elf + $addr - 0xFF000
    if ((Md5 (Get-Bytes $pos $b.Length)) -ne $old) { Die ('0x{0:X6} 的内容不对，版本不同。' -f $addr) }
    [void]$writes.Add(@($pos, $b))
}
Add-Words $Common

# RES.RBB 第 1372 项 = en00_m127（未压缩，长度不变）
$motPos = $data + [BitConverter]::ToUInt32($h, $p + 10 + 8 * 1372)
$motLen = [int]([BitConverter]::ToUInt32($h, $p + 14 + 8 * 1372) -band 0x7FFFFFFF)
if ($motLen -ne 26016) { Die 'en00_m127 的大小不对，版本不同。' }
$src = Get-Bytes $motPos $motLen
if ((Md5 $src) -ne $MotOld) { Die 'en00_m127 的内容不对，可能已经打过补丁，或者版本不同。' }
$d = Expand ([Convert]::FromBase64String($Mot))
$new = New-Object byte[] $motLen
$i = 0; $o = 0
while ($i -lt $d.Length) {
    $from = [int][BitConverter]::ToUInt16($d, $i)
    $n = [int][BitConverter]::ToUInt16($d, $i + 2)
    $k = [int][BitConverter]::ToUInt16($d, $i + 4)
    [Array]::Copy($src, $from, $new, $o, $n)
    [Array]::Copy($d, $i + 6, $new, $o + $n, $k)
    $i += 6 + $k; $o += $n + $k
}
if ((Md5 $new) -ne $MotNew) { Die 'en00_m127 生成失败。' }
[void]$writes.Add(@($motPos, $new))

if ($isZh) {
    Write-Host '识别为：aikika 汉化版（会加入菜单选项）'
    Add-Words $ZhOnly
    Add-Block $MenuAddr $MenuOld $Menu
    $t = [Convert]::FromBase64String($Tex)
    if ($t.Length -gt $texLen) { Die '菜单贴图放不下。' }
    $pad = New-Object byte[] $texLen
    [Array]::Copy($t, $pad, $t.Length)
    [void]$writes.Add(@($texPos, $pad))
    [void]$writes.Add(@(($entry + 4), [BitConverter]::GetBytes([uint32]([uint32]2147483648 + $t.Length))))
} else {
    Write-Host '识别为：日版（不含菜单选项，左右反转直接生效）'
    Add-Words $JpOnly
}
$elfSize = [int]$files['SLPM_659.45'][1]
$script:fs.Close()

Write-Host '正在复制 ISO，请稍等……'
[IO.File]::Copy($Iso, $Out)
[IO.File]::SetAttributes($Out, 'Normal')
$script:fs = [IO.File]::Open($Out, 'Open', 'ReadWrite', 'None')
foreach ($w in $writes) {
    [void]$script:fs.Seek($w[0], 'Begin')
    $script:fs.Write($w[1], 0, $w[1].Length)
}
$script:fs.Flush()
$e = Get-Bytes $elf $elfSize
$script:fs.Close()
$u = New-Object 'uint32[]' ([int][Math]::Floor($elfSize / 4))
[Buffer]::BlockCopy($e, 0, $u, 0, $u.Length * 4)
$crc = [uint32]0
foreach ($x in $u) { $crc = $crc -bxor $x }
Write-Host "完成：$Out" -ForegroundColor Green
Write-Host ('PCSX2 CRC：{0:X8}' -f $crc)
Write-Host '请重新启动游戏，不要读旧的即时存档；记忆卡存档可以照常用。'
