# Leaf（PC）研究笔记

Leaf / AQUAPLUS 早期 Windows 作品的数据格式、版本差异、免光盘和 BGM 补丁记录。

| 文档 | 内容 |
|---|---|
| [`to-heart-scn.md`](to-heart-scn.md) | To Heart：`LVNS3SCN.PAK` 剧本格式（LEAFPACK、LZSS、文本编码），1997 / 2003 版剧本差异 |
| [`to-heart-exe.md`](to-heart-exe.md) | To Heart 主程序：光盘检测与免光盘、`_inmm`、存档加密与两版互通、256 色提示、2003 版被隐藏的画面尺寸、注册表 |
| [`hatsune.md`](hatsune.md) | 初音のないしょ!!：光盘结构、抓音轨、各程序的光盘检测和“已在运行”检测 |

## 要点

- 早期 Leaf 作品的 CD 音乐都可以用 `_inmm` 2.38 接管，但 **mp3 必须是 CBR**。用 VBR 的话，曲子放一段就会停。
- To Heart 1997 版和 2003 版的存档格式完全相同，可以互相通用（前提是两边的剧本包相同）。

本目录不包含游戏文件、解包出的剧本文本或密钥。
