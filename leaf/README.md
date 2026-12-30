# Leaf（PC）研究笔记

Leaf / AQUAPLUS 早期 Windows 作品的数据格式、版本差异、免光盘和 BGM 补丁记录。

| 文档 | 内容 |
|---|---|
| [`to-heart-scn.md`](to-heart-scn.md) | To Heart：`LVNS3SCN.PAK` 剧本格式（LEAFPACK、LZSS、文本编码），1997 / 2003 版剧本差异 |
| [`to-heart-dat.md`](to-heart-dat.md) | To Heart：`LVNS3DAT.PAK` 素材格式（LEAFPACK 文件表、LZSS、LF2 图像、KNJ 字库、P16 音效、LFG）、SCN 文件内部的块结构 |
| [`to-heart-exe.md`](to-heart-exe.md) | To Heart 主程序：光盘检测与免光盘、`_inmm`、存档加密与两版互通、256 色提示、2003 版被隐藏的画面尺寸、注册表 |
| [`hatsune.md`](hatsune.md) | 初音のないしょ!!：光盘结构、抓音轨、各程序的光盘检测和“已在运行”检测 |
| [`shizuku.md`](shizuku.md) | 雫：1996 年 Windows 版与「雫Origin」（2009 年《痕》同捆）的程序、剧本差异，次回预告，LFG 图像格式，存档与 CG 鉴赏 |
| [`tools/shizuku-lfg-viewer.html`](tools/shizuku-lfg-viewer.html) | 雫：LFG 图像查看器（网页，两版通用，需要自备 EXE 和 `MAX_DATA.PAK`） |

## 要点

- 早期 Leaf 作品的 CD 音乐都可以用 `_inmm` 2.38 接管，但 **mp3 必须是 CBR**。用 VBR 的话，曲子放一段就会停。
- To Heart / 初音のないしょ（LVNS3 引擎）**循环播放时会把终点设成“轨长 − 2 秒 37 帧”**。音轨结尾要留约 2.5 秒静音，否则淡出会被切掉。
- To Heart 1997 版和 2003 版的存档格式完全相同，可以互相通用（前提是两边的剧本包相同）。

## 另一轮研究的其他记录（未在此复核）

- **To Heart 1997 版 `image.cue`**：数据轨（`MODE1/2048`）实际是 20,080 个扇区，cue 里错算成 19,930。有些挂载工具会因此截掉 `STAFF/` 和 `LVNS3SCN.PAK` 的结尾。
- **To Heart 2003 版 `TOHEART.cue`**：Track 03～35 缺少 `INDEX 00`，`INDEX 01` 整体晚了 2 秒。前移 `-00:02:00` 并补回 `INDEX 00` 后，与 1997 版的音轨扇区完全对齐。
- **WHITE ALBUM（1998）在 64 位系统上安装**：原版安装程序是 16 位的 InstallShield 3，跑不起来。可以直接从 `_SETUP.1`（PKWARE DCL 压缩）解出全部 27 个文件，再写入 `HKCU\Software\Leaf\WhiteAlbum\InstallDir`，就能运行。

本目录不包含游戏文件、解包出的剧本文本或密钥。
