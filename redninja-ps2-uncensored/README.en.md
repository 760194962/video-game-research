# Red Ninja: Kekka no Mai / 紅忍 血河の舞 (PS2): dismemberment and controls patch

[中文](README.md) | English

| Item | Value |
|---|---|
| Japanese version | `SLPM-65945`, PCSX2 CRC `93DC1B9F` |
| Chinese translation (by aikika, based on the Japanese version) | CRC `744517C4` |
| US version, used for comparison | Red Ninja: End of Honor, `SLUS-20714`, CRC `6B0F338D` |

**Beheading, leg cutting and body cutting were not removed from the Japanese version. A single region check turns them off.** The code, cut-surface models, motions and blood textures are all still on the disc.

> Addresses are EE memory addresses. File offset = address − `0xFF000`.
> Dismemberment and the camera sensitivity option were tested in PCSX2 with the Chinese version and work. Patching the Chinese version with the ISO patcher gives an image byte-identical to the one that was tested. **Not tested in game**: the original Japanese disc, the pnach files, real hardware.

---

## 1. Usage

You only need your own image of the Japanese or Chinese version, not the US disc. Use one of these:

### Patch the ISO (Windows)

Download [`RedNinja_Patch.bat`](RedNinja_Patch.bat) and [`RedNinja_Patch.ps1`](RedNinja_Patch.ps1) into the same folder and drag the ISO onto the `.bat`. It writes a new `(Patched).iso` next to the original, which is left unchanged.

| Image | Changes | CRC after patching |
|---|---|---|
| Japanese | Dismemberment restored (same beheading motions as the US version), camera left / right inverted | `83CC9BA4` |
| Chinese | Dismemberment restored (same as above), plus 左右反转 (invert left / right) and 镜头灵敏度 (camera sensitivity) in the pause menu's 操作 (controls) page | `C8010A2B` |

Restart the game after patching and do not load old save states. Memory card saves still work.

The patcher's messages are in Chinese:

| Message | Meaning |
|---|---|
| `识别为：日版` / `识别为：aikika 汉化版` | Detected: Japanese version / Chinese translation |
| `正在复制 ISO，请稍等……` | Copying the ISO, please wait |
| `完成：…` | Done, followed by the output path |
| `已经存在，请先移走：…` | The output file already exists; move it away first |
| `可能已经打过补丁，或者版本不同` | Already patched, or a different version |
| `这不是 PS2 光盘镜像` | Not a PS2 disc image (must be `.iso`; compressed formats are not supported) |

### pnach (PCSX2)

Put the file from [`pnach/`](pnach/) that matches your CRC into the `cheats` folder and enable it in the game's properties. The files for the Japanese and Chinese versions restore dismemberment and invert camera left / right; the US file only has the inversion. There are no menu options. A pnach cannot replace motion data on the disc, so 117 or 118 is used whenever motion 127 is picked.

## 2. Region variable

`0x486F00`, hardcoded at boot by `0x100238`.

| Value | Region | Dismemberment | German-only cutscenes |
|---|---|---|---|
| 0 | Value used by the US version | Yes | No |
| 2 | Germany | No | Yes (`IGM104AG`, `IGM801G` and others) |
| 3 | Japan | No | No |

The Japanese executable contains entries for the German cutscenes but never reaches them. It reads or writes this variable in 26 places; only the one below disables dismemberment.

## 3. Dismemberment

`0x23B320`: can this enemy be cut?

```
v0 = region - 2
if ((unsigned)v0 < 2) return 0;     // 0x23B330: "no" for both Germany and Japan
```

The same function in the US version is at `0x237D48` and only checks for Germany.

| Address | Original | New | Effect |
|---|---|---|---|
| `0x23B330` | `1440003B` | `00000000` | Removes the region check |
| `0x23A084` | `14500012` | `10000012` | Picks beheading motions from the overseas set |

Used by the pnach files only:

| Address | Original | New | Effect |
|---|---|---|---|
| `0x23FF94` | `03E00008` | `080D9C60` | After the dismemberment motion lookup, jumps to new code at `0x367180` that replaces 127 with 117 or 118 |

**Beheading motions** (enemy motion `en00_mNNN`, one of three at random):

| | Overseas | Japan |
|---|---|---|
| Candidates | 117 / 118 / 127 | 117 / **119** / 127 |
| 119 | Not present | Japan only, the head stays on |
| 127 | 20464 bytes | Slightly different, 26016 bytes |

All other enemy dismemberment motions are byte-identical between the two versions.

Motion 127 (`RES.RBB` entry 1372) is the same performance in both versions: 265 frames, with identical movement and hand / foot targets. Only joint angles differ. The head differs by 12 degrees on average and 33 at most (frame 165); the torso and shoulders by 2–5 degrees on average. The Japanese version has an extra attachment point, `bb_hanger`, which follows the head and neck throughout and is probably where the wire attaches.

The ISO patcher replaces the Japanese 127 with the US one, zero-padded to the original length. The script stores only the difference between the two and rebuilds the motion from the Japanese data in your image, so no US disc is needed.

Motion track format: `bone-R` / `bone-T` (16 bytes), then u16 type, u16, u16 bytes per key, u16 key count. `-R` keys are 20 bytes (quaternion xyzw, time); `-T` keys are 28 bytes (x, dx, y, dy, z, dz, time). Hands and feet use IK targets (`ik_*_tgt_*`) plus elbow / knee direction points (`pv_*`).

**Cut-surface models**: `skin_kubi` (neck), `skin_asi` (leg) and `skin_cut_02` / `skin_cut_03` (body) in the enemy models, toggled by `0x22E568`. Models are the same size in both versions and differ by 13 bytes each. Some bosses and special enemies lack these parts and could never be cut.

**Blood**: `blood1`–`3`, `blodsplashfinal`, `bs02_blood_tex`, `cl01_akemi_blood` and the other blood textures are byte-identical, and the blood spray function is the same.

### Not confirmed

- The pre-rendered videos (`.PSS` in Japan, `.GSS` in the US) were not compared scene by scene.
- `0x133338` has extra conditions in the Japanese version: special kills cannot be triggered again while an enemy is in state 8 or 10, or has a certain flag. This looks like a guard against double triggering, but was not tested.

## 4. Camera

`0x16D5E0` handles the right stick; `0x1479E8` adds the result to yaw (`+0xD84`) and pitch (`+0xD80`).

| Address | Contents |
|---|---|
| `0x16F2A0` | Third-person yaw factor, `5e-5`. Making it negative inverts left / right (`3C013851` → `3C01B851`) |
| `0x16F2B4` | Third-person pitch factor, `-7e-5` |
| `0x16E71C` | Reads the up / down inversion setting |

The US yaw factor is at `0x16CC08`.

Settings live in the 256 bytes starting at `*(0x70003FF8) + 0xD30`, which are written to the save file as one block: `+0xD30` vibration, `+0xD34` up / down inversion. The Chinese version's patch changes `+0xD34` to byte access, then stores left / right inversion in the freed `+0xD35` and sensitivity in `+0xD36` (−2 to 2, for 0.4 / 0.7 / 1.0 / 1.4 / 1.8×).

The new code sits in the unused "MODEL TEST" debug page (`0x366DA0`). Source: [`tools/source.py`](tools/source.py).

## 5. Left stick: walking and running

Stick tilt has a 0.3 dead zone subtracted, is divided by 0.6, then multiplied by 128.

| Threshold | Stick tilt | Effect |
|---|---|---|
| 35 (immediate) | about 46% | Start moving |
| 146 (`0x4A059C`) | about 98% | Walk to run |
| 100 (`0x4A05A0`) | about 77% | Run back to walk |

Because the last two differ, easing off slightly while running does not drop you to a walk. PCSX2 scales up stick input by default, so running starts at a smaller physical tilt.

**Tilt the left stick first, then hold L2, to stay at walking speed.** Pressing L2 while standing still crouches instead.

## 6. `RES.RBB`

```
SBRIDX   u32 size, then 8 bytes per entry: offset, size (top bit = zlib-compressed)
TYPE     4-byte type per entry
EXIX     4 bytes per entry
data     starts at the next 2 KiB boundary
```

| Type | Contents |
|---|---|
| `QMX*` | Models (`MFZQ`) |
| `QMO*` / `QMA*` | Skeletons and cameras / motions (`QMO0`) |
| `QTX*` | Textures (`MFZQ`) |

The menu text texture `text.qtx` is entry 45 (counting from 0): 512×256, 4bpp, pixels from `0x200`. It is uploaded as a 64×256 32-bit image, so it has to be unswizzled using the GS memory layout.

## 7. Credits

- Chinese translation: **aikika**. The patch's menu text texture was made by adding characters to aikika's texture. The image shown when the game starts, which carries the translator's credit, is not changed.
- The added characters are drawn with [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng) (OFL); the rest reuse the translation's existing texture.

No game images are included; bring your own.
