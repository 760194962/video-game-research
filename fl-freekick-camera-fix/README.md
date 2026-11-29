# FL-FreeKick-Camera-Fix

SP Football Life 2026 / 2027（PES2021 底）任意球镜头修复工具。

FL 的所有 gameplay 在任意球踢出后会立刻切镜头；原版 PES21 则会保持镜头跟着球。
差别只在 `Data\dt18_all.cpk` 里 `constant_match.bin` → `cameraInplay.o` 偏移 36 的一个 int：

| 值 | 效果 |
|---|---|
| `0` | 踢出后立刻切镜头（FL23–FL27 默认） |
| `2` | 踢出后保持镜头（PES21 默认） |

`cameraSetplay.o` 的标志位（偏移 12、32）单独改没有效果。

## 用法

把 `FK_Camera_Fix.bat` 和 `FK_Camera_Fix.ps1` 放到游戏根目录（和 `Data` 文件夹同级），然后：

- 双击 `FK_Camera_Fix.bat` → 改成 `2`（保持镜头）
- `FK_Camera_Fix.bat off` → 还原成 `0`
- `FK_Camera_Fix.bat status` → 只看当前值

改完回主菜单即生效，不用重启游戏。每次在 Switcher 里换完玩法后再跑一次即可。
运行前先关掉 Switcher / 游戏，否则文件被占用写不进去。

脚本只写这 4 个字节；每个不同的原文件首次修改前会备份到 `_backup_fkcam\dt18_all.cpk.<md5前8位>.bak`。
不依赖固定偏移：脚本会在 cpk 里找 `cameraInplay.o` 的模块表项（`nameOff, dataOff, size=0x50`，相对表头），
再定位 `dataOff + 36`；值不是 0 或 2 时拒绝修改。

## 已测试的玩法包（来自 FL27 Switcher 内嵌资源）

| 包 | 原 MD5 | 位置 | 结果 |
|---|---|---|---|
| GP FL27 | `d5a472e12ce474b00d2db8fc8b9f8c00` | `0x1954` | 0 → 2 |
| GP FL26 | `04a6ef99becaa2715f480c5bbc84ed68` | `0x194E` | 0 → 2（改后 `12909721291726124ab9dd3b3886e9eb`，已在游戏内确认有效） |
| FL 包 | `ee5faf0673298f4fd4a7a61ee993e18a` | `0x194E` | 0 → 2 |
| FL 包 | `41619dd0af7a815c0981a84391206536` | `0x194E` | 0 → 2 |
| FL 包 | `dae72969d60ad17db8877c64c0c1520a` | `0x114E` | 0 → 2 |
| GP PES20 / PES21 | `049fbcae…` / `06e75ffd…` | — | 无 `cameraInplay.o`，不需要改 |

## 直接改 Switcher（可选）

`FL27 Switcher.exe` 把各玩法包作为资源原样（未压缩）内嵌，可直接改 exe 里的同一字节，
这样在 Switcher 里切任何 FL 玩法都自带修复。FL27 Switcher（2026-11-08 版）里 5 个 FL 包的位置：
`0xA5308, 0xE4C0A, 0x124512, 0x16361A, 0x1A1F22`（原值均为 0，改为 2）。
Switcher 更新后偏移会变，需要重新定位。
