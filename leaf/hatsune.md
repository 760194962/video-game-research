# 初音のないしょ!!（Leaf 1997 Fan Disc）免光盘与 BGM

光盘：`[971128]`，CloneCD 镜像（`.ccd/.img/.sub`）。

## 1. 光盘结构

| 轨道 | 内容 |
|---|---|
| 1 | 数据轨（MODE1，ISO 9660） |
| 2～31 | CD-DA 音乐，共 30 首。第 2 轨约 10 秒声音，加上下一轨 2 秒的 pregap，共 12 秒 |

数据轨根目录（节选）：

| 路径 | 说明 |
|---|---|
| `HATUNENO` | 0 字节的标记文件，`HATUNE.EXE` 靠它找光盘 |
| `HA_HBO.PAK` `HA_HD1～4.PAK` `HA_HIL.PAK` `HA_HNE.PAK` | `HATUNE.EXE` 画廊用的数据包，约 46 MB。**硬盘安装时不会拷贝** |
| `HATUNE\` | `HATUNE.EXE`、`HA_PACK0/1.PAK`、`LEAFLOGO.PAK` |
| `NOVEL\` | `VNHAT.EXE`（初音のないしょ 本篇）、`VNHATDAT.PAK` |
| `LFIGHT97\` | `LFIGHT97.EXE`（Leaf Fight 97） |
| `HBYH\` | `HBYH.EXE` |
| `OMAKE\` | 附赠文件 |

## 2. 抓音轨

- 音乐轨的范围以 `.ccd` 中各轨 `INDEX 1` 的 PLBA 为起点，到下一轨的 `INDEX 1`（最后一轨到 lead-out `0xA2`）为止。每个扇区 2,352 字节，44.1 kHz、16 bit、立体声。
- `.img` 中的音频是 **s16le**（按 s16be 读，平均音量约 −5 dB，就是一片噪音）。
- 用 ffmpeg 编码时**必须是 CBR**：`-c:a libmp3lame -b:a 320k`。最初用的是 VBR（`-q:a 2`），_inmm 2.38 读这种文件时长和位置算错，OP 曲放一段就停；改成 CBR 后正常。

## 3. 各程序

全部用 `_inmm` 接管 CD 音乐（改法同 To Heart，见 [`to-heart-exe.md`](to-heart-exe.md) 第 2 节）：`HATUNE.EXE`、`VNHAT.EXE`、`LFIGHT97.EXE`、`HBYH.EXE`。

### `HATUNE.EXE`

- **光盘检测**：函数 `0x407DB0`（`0x71B0`）对 a～z 每个盘符调用 `GetDriveTypeA`，只看固定盘、网络盘、光驱和 RAM 盘（类型 3／4／5／6），再尝试 `OpenFile("X:\Hatuneno")`。找到后把 `"X:\"` 写进输出缓冲区并返回 1，之后用 `"%s%s"` 拼出 `HA_HD1.PAK` 等数据包的路径。找不到时，进入画廊会弹「「初音のないしょ」のＣＤを入れてください。」。
  - 补丁：`8B 44 24 08 C6 00 00 B8 01 00 00 00 C3`。作用是把输出缓冲区设成空字符串，然后返回 1，这样数据包都从当前目录读。另外要把光盘根目录那 7 个 `HA_*.PAK` 拷进游戏文件夹。
  - 检测只在打开画廊的 4 个入口调用，不在启动时。
- **启动时的“已在运行”检测**：用 `EnumWindows` 遍历所有窗口，只要有一个标题**以「初音のないしょ」开头**，就把它切到前台，然后自己退出。如果之前的进程残留在后台，或者开着标题以这几个字开头的其他窗口，就会表现为“双击没反应”。实际遇到过，结束残留进程后正常。`VNHAT.EXE`、`LFIGHT97.EXE`、`HBYH.EXE` 也有相同的检测。
- 全屏切换（模式 0）的代码是循环调用 `ChangeDisplaySettingsA` + `Sleep(500)`，直到 `GetSystemMetrics` 读回 640×480 才停，中间没有退出条件。在不支持这个分辨率的环境下可能会卡住（未实测）。启动时默认用窗口模式（模式 1），不受影响。

### `VNHAT.EXE`

没有光盘检测。只检查当前目录所在的盘符是不是固定磁盘（`GetDriveTypeA` == 3），不是就弹「ＨＤＤにインストールしてから実行して下さい」。

### `LFIGHT97.EXE`、`HBYH.EXE`

没有光盘检测，只用到 CD 音乐。

## 4. 其他

- 硬盘安装后的 `HA_PACK0/1.PAK` 和 `HATUNE.EXE`（打补丁前），与光盘上的版本逐字节相同。
