# video-game-research

游戏存档 / 数据格式研究笔记与工具。
Notes and tools for video game save / data format research.

## 存档研究 / 转换 · Save research & conversion

| 目录 Directory | 平台 Platform | 内容 | Description |
|---|---|---|---|
| [`esprade-psi/`](esprade-psi/) | Switch / PS4 | エスプレイドΨ 存档结构、解锁要素、解锁工具 | ESP Ra.De. Psi save layout, unlockables and an unlock tool |
| [`m2-shottriggers/`](m2-shottriggers/) | 通用 Generic | M2 引擎：`mdf` 解密、PSB 读取、存档结构计算 | M2 ShotTriggers engine tools: `mdf` decryption, PSB reader, save struct layout |
| [`doa2u-save-transfer/`](doa2u-save-transfer/) | Xbox | Dead or Alive Ultimate 档案存档 `ups.dat` 跨主机迁移 | Move Dead or Alive Ultimate profile saves (`ups.dat`) between consoles / xemu / Xbox 360 |
| [`fatalframe1-save-converter/`](fatalframe1-save-converter/) | Xbox | 零 ~zero~ / Fatal Frame 日版 ⇄ 美版存档互转 | Convert Fatal Frame saves between the Japanese and US versions |
| [`ninjagaidenblack-save-manager/`](ninjagaidenblack-save-manager/) | Xbox | Ninja Gaiden Black 存档管理器与存档格式研究 | Ninja Gaiden Black save manager (slot, chapter, play time, difficulty) and save format notes |
| [`silenthill4-xbox-save-research/`](silenthill4-xbox-save-research/) | Xbox | Silent Hill 4: The Room 存档系统逆向与工具 | Reverse engineering of the Silent Hill 4: The Room save system, plus a Python tool |
| [`daioujou-ble-360/`](daioujou-ble-360/) | Xbox 360 | 怒首領蜂大往生 ブラックレーベル EXTRA 解锁条件、隐藏全开指令、存档结构与工具 | DoDonPachi Dai-Ou-Jou Black Label EXTRA unlock logic, hidden unlock-all command, save layout and tool |
| [`ketsui-extra-360/`](ketsui-extra-360/) | Xbox 360 | ケツイ EXTRA 解锁条件、存档结构、校验和与工具 | Ketsui EXTRA unlock logic, save layout, checksums and tool |
| [`hakomasu-research/`](hakomasu-research/) | Xbox 360 | THE IDOLM@STER 存档格式与游戏逻辑研究 | THE IDOLM@STER save format and game logic research (accessories, achievements, auditions) |
| [`metroidprime2-gc-save-research/`](metroidprime2-gc-save-research/) | GameCube | Metroid Prime 2: Echoes 存档结构、日美差异、美版→日版转换与图鉴全扫工具 | Metroid Prime 2: Echoes save format, US/JP differences, US→JP converter and logbook filler |
| [`spyfiction-ps2-save-research/`](spyfiction-ps2-save-research/) | PS2 | Spy Fiction 存档结构、解锁条件、全开与日版→美版转换工具 | Spy Fiction save layout, unlock logic, unlock and JP→US conversion tool |
| [`ever17-ps2-save-research/`](ever17-ps2-save-research/) | PS2 | Ever17 Premium Edition 存档结构、校验和、全局标志、已读 / 选项 / CG 编号与「正常 100%」存档工具 | Ever17 Premium Edition save layout, checksums, global flags, read / choice / CG numbering and a "legit 100%" save tool |
| [`ps2-memcard-manager/`](ps2-memcard-manager/) | PS2 / PCSX2 | PCSX2 文件夹卡 / 记忆卡镜像浏览与存档导入导出 | Browse PCSX2 folder cards and memory card images; copy, import and export saves |
| [`timecrisis4-ps3-save-research/`](timecrisis4-ps3-save-research/) | PS3 | タイムクライシス4 原版与 Arcade Ver. 存档结构、解锁标志与解锁工具 | Time Crisis 4 (original and Arcade Ver.) save layout, unlock flags and unlock tool |
| [`ps3-userid-counter-reset/`](ps3-userid-counter-reset/) | PS3 | `lastCreatedUserId` 用户 ID 计数器原理与重置工具 | How the PS3 `lastCreatedUserId` counter works and a tool to reset it |

## 补丁 / 逆向研究 · Patches & reverse engineering

| 目录 Directory | 平台 Platform | 内容 | Description |
|---|---|---|---|
| [`ninja-gaiden-black-patch-research/`](ninja-gaiden-black-patch-research/) | Xbox | Ninja Gaiden Black `default.xbe` 补丁整理（镜头、R3、HDDKey） | Ninja Gaiden Black `default.xbe` patch notes: camera, R3 default, camera speed, HDDKey check |
| [`redninja-ps2-uncensored/`](redninja-ps2-uncensored/) | PS2 | 紅忍 血河の舞：日版断肢限制的解除、镜头左右反转与灵敏度菜单、走跑阈值、`RES.RBB` 格式 | Red Ninja: Kekka no Mai: restoring dismemberment in the Japanese version, camera inversion and sensitivity menu, walk/run thresholds, `RES.RBB` format |
| [`fl-freekick-camera-fix/`](fl-freekick-camera-fix/) | PC | SP Football Life 2026 / 2027 任意球镜头修复 | Free-kick camera fix for SP Football Life 2026 / 2027 (PES2021-based) |
| [`leaf/`](leaf/) | PC | Leaf 早期作品：To Heart 剧本格式与 1997/2003 版差异、存档加密、免光盘、`_inmm` BGM；初音のないしょ!!；雫 1996 年版与 Origin 差异、LFG 图像格式与查看器 | Early Leaf titles: To Heart script format and 1997/2003 differences, save encryption, no-CD and `_inmm` BGM patches; Hatsune no Naisho!!; Shizuku 1996 vs. bundled "Origin" differences, LFG image format and viewer |
| [`sayonara-wo-oshiete-pc/`](sayonara-wo-oshiete-pc/) | PC | さよならを教えて：2001 年 CD 版（AVG32）与下载版（SiglusEngine）的素材、动画编号、剧本文字差异 | Sayonara o Oshiete: differences between the 2001 CD release (AVG32) and the download edition (SiglusEngine) in assets, animation numbering and script text |

## 画面 / 演出研究 · Graphics & visual effects

| 目录 Directory | 平台 Platform | 内容 | Description |
|---|---|---|---|
| [`acecombat3-electrosphere-particles/`](acecombat3-electrosphere-particles/) | PS1 | Ace Combat 3 ELECTROSPHERE 任务即时粒子演出的原理、公式与复原 | How the real-time particle scene in Ace Combat 3's ELECTROSPHERE mission works, with formulas and a recreation |
| [`gits-ps1-title-screen/`](gits-ps1-title-screen/) | PS1 | 攻殻機動隊标题界面：环带背景、遮罩位金属 Logo、PEX 解压 | Ghost in the Shell title screen: ring background, mask-bit metal logo, PEX unpacking |

## 其他（独立仓库）· Other (separate repositories)

- **WHITE ALBUM2 粤文化补丁** · WHITE ALBUM2 Cantonese patches: [PC (EXTENDED EDITION)](https://github.com/760194962/WA2EE-Cantonese-Patch) · [PS3](https://github.com/760194962/WA2-PS3-Cantonese-Patch)
- **学校であった怖い話 / 晦-つきこもり 存档互转**（Switch ⇄ SFC `.srm`）· Gakkowa / Tsukikomori save converter between Switch and SFC emulator `.srm` (web app): <https://760194962.github.io/Gakkowa-Tsukikomori-Save-Converter/>

各子目录由原独立仓库合并而来，保留了完整提交历史（`git log -- <目录>` 可查）。原仓库的 Releases（编译好的 exe / 补丁包）仍在各自原仓库中。
Each directory was merged from its original standalone repository with full commit history (`git log -- <dir>`). Releases (prebuilt exe / patch packages) remain on the original repositories.

本仓库不包含任何游戏本体文件、解包出的游戏数据或密钥；需要自行从自己的主机导出。
This repository contains no game files, extracted game data or keys; dump them from your own console.
