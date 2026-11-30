# Metroid Prime 2: Echoes（GameCube）存档研究

| 项目 | 美版 | 日版 |
|---|---|---|
| 游戏代码 | `G2ME01`（Metroid Prime 2 Echoes） | `G2MJ01`（Metroid Prime 2 Dark Echoes） |
| 存档文件 | `01-G2ME-MetroidPrime2.gci`，3 块（0x6000 字节） | `01-G2MJ-MetroidPrime2.gci`，同大小 |
| 存档槽头里的数据哈希 | `44BFC715` | `E156FDAF` |

> 结论来自两版主程序（`main.dol`）的反汇编，以及两张光盘里的 SAVW / MLVL / HINT 资源；用一份美版存档和一份日版存档逐字段核对过，两份存档按本文模型解析后长度全部吻合。
> 美版→日版转换后的存档已在 Dolphin 和 mp2-nx 上做过初步测试，读档正常（**模拟器初步确认**，未在实机上测试）。

[English below](#english)

---

## 1. GCI 结构

| 偏移（.gci） | 内容 |
|---|---|
| 0x0000 – 0x003F | GCI 头（游戏代码、文件名、块数等） |
| 0x0040 – 0x203F | 横幅 / 图标 / 注释块 |
| 0x2040 – 0x403F | 存档数据槽 A（0x2000 字节） |
| 0x4040 – 0x603F | 存档数据槽 B（同格式的另一份） |

每个数据槽：

| 槽内偏移 | 内容 |
|---|---|
| 0x00 | 校验值 = `~CRC32(槽内 0x04 – 0x1FFF)`（标准 zlib CRC32 取反） |
| 0x04 | u32 保存计数 |
| 0x08 | u32 **游戏数据哈希**（见第 3 节），美 `44BFC715` / 日 `E156FDAF` |
| 0x0C | u32（含义未查） |
| 0x10 | 3 字节：存档 1 – 3 是否已使用 |
| 0x13 | `SAVH` |
| 0x17 | 系统数据 `SYST`，0xC0 字节缓冲区 |
| 0xD7 | 4 个选项块 `OPTN`，每个美版 0x20、日版 0x40 字节 |
| 头部之后 | 3 个游戏存档位，各 `(0x2000 − 头部大小) ÷ 3` 字节：美版头部 0x157、每位 0xA38；日版头部 0x1D7、每位 0xA0D |

各块内部是**位流**：MSB 在前，字段按位紧密排列。常见写法是"值域 N 的字段占 `bitlen(N)` 位"。块的开头和结尾有 4 字符标记（`SYST`/`SYND`、`OPTN`、`GMST`…`GMND`），方便定位。

## 2. 各块字段

### 2.1 `SYST` 系统数据（整张存储卡共用）

`'SYST'` → 2 位：上次使用的存档位（0 – 2）→ 每个世界 SAVW 里每个过场动画 1 位（"可跳过"标记，世界按 MLVL ID 升序）→ 系统变量表 → `'SYND'`。

系统变量表按名字排序写入，每项占 `bitlen(最大值 − 最小值)` 位。其中 11 项写死在主程序里，8 项来自各世界 SAVW 的 system env var：

| 变量 | 位数 | 作用 |
|---|---|---|
| `AllPickupsFound` | 1 | 道具全收集 |
| `AutoMapperPaneMode` | 2 | |
| `FreezeInstructionsFirstPerson` / `FreezeInstructionsMorphBall` | 2 / 2 | |
| `HardModeCompleted` | 1 | 困难难度通关（分镜画廊） |
| `IngAttachedWarningCount` | 2 | |
| `LogbookLegendVisible` | 1 | |
| `NormalModeCompleted` | 1 | 普通难度通关（草图画廊、困难模式） |
| `PercentScans` | 7 | 图鉴扫描最高百分比（40/60/80/100% 解锁四个画廊） |
| `PowerbombPickupMessages`、`SeenIntroText` | 1 / 1 | |
| `UnlockMap0`、`UnlockMap1`、`UnlockMusic1` – `UnlockMusic6` | 各 1 | 来自 SAVW |

画廊解锁取决于这些系统变量，跟具体哪个存档位无关。

### 2.2 `OPTN` 选项

`'OPTN'` 之后依次是 9 个数值，值域分别为 2、8、60（偏移 30）、60（偏移 30）、20（偏移 10）、105、100、255、255。之后是 6 个开关位，再后面是 4 组各 2 位。
**日版在第 2 – 9 个数值后面各多写一个 32 位浮点数，等于该数值 ÷ 值域。** 所以日版选项块大了一倍。

### 2.3 `GMST` 游戏存档位

1. `'GMST'`、存档时间（32 位，秒）、3 个开关位、u32，以及游戏时间（64 位 double，拆成两个 32 位写）。
2. 4 个玩家状态（`'PLST'` … `'SCAN'`）。只有第一个是实际进度。
   - `PLST` 头字段，然后 `'PRST'` 和 109 项道具中需要保存的项：每项存"数量, 上限"，各 `bitlen(上限)` 位，共 186 位。第 42 项是能量罐、43 强力炸弹、44 导弹、45/46 暗光弹药、47 道具收集率。
   - `'POWR'` 后是**扫描表**，每项 2 位：第 1 位是"已扫描完成"，第 2 位含义未查。表的内容是 4 个内置项，再加上各世界 SAVW 的 scan 列表按世界顺序拼接、去重。美版 4 + 815 = 819 项，日版 4 + 817 = 821 项。
   - 两个 9 位字段，然后 `'SCAN'`。
3. 提示表：HINT 资源里每条提示存 2 位状态加 32 位浮点计时。美版 44 条，日版 42 条。
4. `'PREV'` 块，共 212 位。
5. 位流到这里按字节对齐。之后是 4 字节浮点、游戏变量表（`AutoMapperDarkWorldButton`，1 位）、1 字节世界数。每个世界依次是 `u32 MLVL ID`、`u16 位数`、世界数据（按字节补齐）。最后是 `'GMND'`。

每个世界的数据：

| 字段 | 位数 | 数量来源 |
|---|---|---|
| 两个 u32 | 64 | |
| 记忆继电器（Memory Relay）状态 | 1 × N | SAVW relay 列表 |
| 区域已到访 / 已有地图 | 2 × 区域数 | SAVW |
| 门（地图上已发现） | 1 × N | SAVW door 列表 |
| 特殊地图对象 | 1 × N | SAVW 最后一个列表 |
| 地图标志 | 1 | |
| 脚本图层总数 | 10 | MLVL：各区域的（图层数 − 1）之和 |
| 各区域第 2 层起的图层开关 | 1 × 总数 | MLVL 图层表 |

## 3. 日美差异

两版存读档的代码结构完全相同。差异只有两类：一是日版选项块多了浮点数；二是**所有列表长度都由光盘数据决定**，而日版（基于欧版修正版）改了一些数据：

| 差异 | 美版 | 日版 |
|---|---|---|
| 数据哈希（槽头 0x08） | `44BFC715` | `E156FDAF` |
| 过场动画跳过标记 | 1064 | 1030（删了美版的 34 个） |
| 扫描表 | 819 | 821（新增 `0B456884`、`B2F44F97`；`89E45B89` 换成 `EFD5D842`；删 `7185DD28`；另有若干项只是换了世界或顺序） |
| 提示 | 44 | 42（删 `SaveStation2`、`FinalBoss`） |
| Temple Grounds 继电器 | 216 | 217（新增 `0011004C`；`0013013E` 换成 `00130269`；`30190225` 移到另一图层，ID 变成 `00190225`） |
| Great Temple 继电器 | 22 | 21 |
| Sanctuary Fortress 继电器 / 门 | 180 | 181（新增 `100A034A`）；门 `000A00BE` 换成 `000A0066` |
| Temple Grounds 区域 6 图层 | 8 | 9（新增 "Missile Trooper Control"，默认关） |
| 前端（FrontEnd）世界 ID | `69802220` | `BFEB893F` |

槽头 0x08 的值应该是游戏数据的哈希：主程序里有一个函数，以 `0x4A41506F` 为初值，把每个世界的 SAVW 内容算出的值异或进去（日版 0x8017DC48）。两版数据不同，所以值也不同。这个函数的结果是否就是写进槽头的值，还没有逐步验证；转换时直接取日版模板存档里的值。只改 GCI 头里的游戏代码时，这个哈希仍是美版的值，各列表长度也都对不上，因此不能直接把美版存档拿给日版用。

## 4. 工具

Python 3。读 RVZ 需要 `pip install zstandard`（只支持 zstd 压缩的 RVZ），读 ISO/GCM 不需要任何第三方库。

```sh
# 1. 从自己的光盘镜像导出存档相关数据（每个版本一次）
python3 mp2_extract.py "Metroid Prime 2 - Echoes (USA).rvz" G2ME.json
python3 mp2_extract.py "Metroid Prime 2 - Dark Echoes (Japan).rvz" G2MJ.json

# 2. 查看存档
python3 mp2_save.py info 01-G2ME-MetroidPrime2.gci --data G2ME.json

# 3. 美版 → 日版（需要任意一份日版存档做模板，借用它的 GCI 头、横幅图标和数据哈希）
python3 mp2_save.py us2jp US.gci JP模板.gci 输出.gci --us G2ME.json --jp G2MJ.json

# 4. 图鉴全扫（美版、日版都可以）
python3 mp2_save.py logbook 存档.gci 输出.gci --data G2ME.json
```

转换规则：
- 继电器、门、扫描、过场按 ID 对应，提示按名字对应，图层按区域加图层名对应。
- 上表中被替换的对象沿用原值。
- 日版独有的两个继电器设为 1（已触发）。依据是美版存档里同区域其他继电器基本都已触发，一份进度相近的日版存档里这两个也是 1。
- 日版独有图层用游戏默认值，日版独有扫描设为未扫。
- 美版独有的项目直接丢弃。

### 已确认

- 按本文模型解析一份美版、一份日版存档，每个块、每个世界的位数都和数据预测完全一致。
- 工具输出的转换后存档能按日版模型完整解析，CRC 正确；道具、游戏时间、地图探索和原存档一致。
- 转换后的存档在 Dolphin 和 mp2-nx 上初步测试，读档正常。

### 尚未确认

- 没有在实机上测试；模拟器上只做了初步测试，没有逐个检查日版独有继电器 / 图层所在房间的状态。
- 扫描表第 2 位、槽头 0x0C 的 u32、`PREV` 块各字段、世界数据开头两个 u32 的含义都没有逐一查明（转换时原样复制）。
- 日版独有继电器 / 图层的取值是推断，不是从代码证明的。
- 槽头 0x08 的值与 SAVW 哈希函数的对应关系没有逐步验证（见第 3 节）。
- 日版 → 美版方向没有实现；欧版没有研究。
- 扫描表按"世界 ID 升序"拼接，依据是世界列表的排序代码；载入流程在代码里是异步的，但实际存档长度和这个顺序吻合。

---

<a id="english"></a>
## English

Save format notes and tools for **Metroid Prime 2: Echoes** (GameCube), US `G2ME01` and Japan `G2MJ01`.
US→JP converted saves have been given an initial test in Dolphin and mp2-nx and load fine (not tested on hardware).

**Layout.** The `.gci` holds a 0x40 header, the banner/icon/comment block (0x40–0x203F), then two 0x2000-byte copies of the save data (0x2040, 0x4040). Each copy is laid out as follows:
- **0x00:** `~CRC32` of bytes 0x04–0x1FFF.
- **0x04:** save counter.
- **0x08:** game-data hash, US `44BFC715` / JP `E156FDAF`.
- **0x0C:** unknown u32.
- **0x10:** 3 file-used flags.
- **0x13:** `SAVH`.
- **0x17:** 0xC0-byte `SYST` block.
- **0xD7:** 4 `OPTN` blocks, 0x20 bytes each (US) or 0x40 (JP).
- **After that:** 3 game files of `(0x2000 − header) / 3` bytes each. US: header 0x157, 0xA38 per file. JP: header 0x1D7, 0xA0D per file.

All blocks are MSB-first bit streams; a field with range N takes `bitlen(N)` bits.

**SYST** holds the last-used file (2 bits) and one "skippable" bit per cutscene in every world's SAVW, with worlds in MLVL-ID order. Then comes a name-sorted map of system variables: `PercentScans` (best logbook %, unlocks the four logbook galleries), `NormalModeCompleted`, `HardModeCompleted`, `AllPickupsFound`, `UnlockMusic1-6` and others (table in §2.1). Galleries depend only on these.

**OPTN** has 9 range-coded values, 6 flags and 4×2 bits. The JP version adds a 32-bit float (value ÷ range) after values 2–9.

**GMST** (one game file) contains:
- **Header:** save time and play time (a double).
- **Player states (4):** inventory (count + capacity for 109 items, 186 bits; item 47 = item %). Then the **scan list**, 2 bits per entry, the first being "scanned". The list is 4 built-ins plus every SAVW scan list concatenated in world order and de-duplicated: US 819, JP 821.
- **Hints:** 2-bit state + float per HINT entry, US 44 / JP 42.
- **`PREV`:** 212 bits.
- **Byte-aligned tail:** a float, the game-variable map, then per world `u32 MLVL id, u16 bit count, data`, and finally `GMND`.

Each world's data, in order:
- **Header:** two u32.
- **Memory relays:** one bit per SAVW relay.
- **Areas:** two bits per area, visited and mapped.
- **Doors:** one bit per SAVW door.
- **Unmappable objects:** one bit per SAVW unmappable object.
- **Map flag:** one bit.
- **Layer count:** 10 bits.
- **Layers:** one bit per script layer (layers 1..n−1 of each area, from the MLVL).

**US vs JP.** The save code is identical in both versions. Besides the OPTN floats, everything that differs comes from disc data: the slot-header hash (apparently an XOR hash over every world's SAVW, function 0x8017DC48 in the JP DOL; the tool copies it from the JP template), cutscene count, scan list, hints, a few relays and doors, and one extra layer in Temple Grounds. The table in §3 lists every changed ID. Changing only the game code in the GCI header leaves the US hash and US list lengths in place, so the JP game cannot read that save.

**Tools** (Python 3; `zstandard` only for RVZ):
- `mp2_extract.py DISC JSON`: exports the save-relevant SAVW/MLVL/HINT data from your own disc image (ISO/GCM or zstd RVZ).
- `mp2_save.py info | us2jp | logbook`: inspects a save, converts US → JP, or marks every logbook scan as scanned. `us2jp` needs any JP save as a template for its header, banner and data hash. Objects are matched by ID, hints by name, layers by area + name. JP-only relays are set to 1, JP-only layers get the game default, JP-only scans start unscanned.

**Not verified:**
- Only an initial emulator test (Dolphin, mp2-nx); no hardware test, and the rooms with JP-only relays/layers were not checked individually.
- Meaning of the second scan bit, slot +0x0C, the `PREV` fields and the two u32 at the start of each world record.
- The values chosen for JP-only relays are an inference, not proven from code.
- JP → US and PAL are not implemented.
