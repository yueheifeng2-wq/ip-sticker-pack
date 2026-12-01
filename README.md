# ip-sticker-pack · 角色表情包批量制作技能

把一个角色 IP 形象，批量做成可以直接发微信 / QQ 聊天的表情包（4 张、8 张、20 张）。

不是「生成几张图」那么简单——这套技能解决的是**做出来能直接用**：背景真透明、文案压在画面上、缩到聊天尺寸还能一眼读出情绪、换风格之后角色还是同一个。

仓库里带**可运行的拼版脚本**、**风格 prompt 配方库**和**质检清单**，是一套能落地的生产规范，不只是提示词合集。

## 效果示例

`examples/` 下是敦煌飞天系列 20 张成品，也是本技能的质量基准：

| | | | |
|---|---|---|---|
| ![收到](examples/敦01_收到.png) | ![多谢](examples/敦02_多谢.png) | ![告辞](examples/敦03_告辞.png) | ![这边请](examples/敦04_这边请.png) |
| ![撒花](examples/敦05_撒花.png) | ![爱你](examples/敦06_爱你.png) | ![绝了](examples/敦07_绝了.png) | ![鼓掌](examples/敦08_鼓掌.png) |
| ![无语](examples/敦09_无语.png) | ![没眼看](examples/敦10_没眼看.png) | ![呵呵](examples/敦11_呵呵.png) | ![就这](examples/敦12_就这？.png) |
| ![加班中](examples/敦13_加班中.png) | ![困了](examples/敦14_困了.png) | ![干饭](examples/敦15_干饭.png) | ![静心](examples/敦16_静心.png) |
| ![离谱](examples/敦17_离谱.png) | ![大佬](examples/敦18_大佬.png) | ![不干](examples/敦19_不干.png) | ![冲鸭](examples/敦20_冲鸭.png) |

## 目录结构

```
ip-sticker-pack/
├── SKILL.md                        技能定义（含 YAML frontmatter，可被 skills 目录直接加载）
├── scripts/
│   └── build_stickers.py           拼版脚本：多张单图 → 网格总览图 + manifest
├── references/
│   ├── styles.md                   风格 prompt 配方库（敦煌 / 蒸汽朋克 / 国潮 / 赛博…）
│   └── quality_checklist.md        质检清单（单张级 + 系列级 + 敦煌级达标线）
├── docs/
│   ├── 技能说明.md                  完整生产规范（质量基线、七条验收标准、反例复盘、已知坑）
│   └── 使用手册.md                  打包方式与工作流速查
└── examples/                       敦煌飞天系列 20 张基准成品
```

## 快速开始

**0. 克隆到 skills 目录**

```bash
git clone https://github.com/yueheifeng2-wq/ip-sticker-pack.git ~/.workbuddy/skills/ip-sticker-pack
```

Windows 路径换成 `%USERPROFILE%\.workbuddy\skills\ip-sticker-pack`。Claude Code 把 `.workbuddy` 换成 `.claude` 即可。

**1. 拼版（脚本已实测通过）**

```bash
pip install pillow

python3 scripts/build_stickers.py \
    --src ./examples --out ./sheet.png \
    --cols 5 --cell 256 --gap 16 --pad 8 --bg "#FFFFFF" --round 24
```

输出：`sheet.png`（1376×1104）+ `sheet.png.manifest.txt`（记录每张图落在第几行第几列）。

| 参数 | 含义 | 默认 |
|---|---|---|
| `--src` | 单张贴纸图所在目录 | 必填 |
| `--out` | 输出拼版图路径（.png） | 必填 |
| `--cols` | 网格列数，行数自动算 | 4 |
| `--cell` | 单元格边长（px） | 512 |
| `--gap` | 格间距 / 外边距（px） | 24 |
| `--pad` | 单元格内留白（px） | 16 |
| `--bg` | `white` / `black` / `gray` / `transparent` / `#RRGGBB` | white |
| `--round` | 单元格圆角（px），0 = 直角 | 0 |
| `--order` | 逗号分隔文件名，控制排列顺序 | 按名称升序 |
| `--manifest` | 清单输出路径 | `<out>.manifest.txt` |

**2. 装进 AI 客户端的 skills 目录**

把整个文件夹放进你的 skills 目录（如 `~/.workbuddy/skills/`、`~/.claude/skills/`），然后直接说：

> 用这个角色做 8 张表情包

默认值、验收标准、工作流会自动生效，不用每次重新解释要求。

## 核心内容

**七条验收标准**：情绪辨识度、肢体动势、线条与上色、遮挡规则、配色、IP 辨识度、缩略可读性。

**一条口诀**：

> 先看脸，再看动作，最后看道具；每张只讲一个情绪，不讲一个流程；风格只是皮肤，不能吃掉角色。

**几个反直觉的结论**（`docs/技能说明.md` 有完整复盘）：

- 道具驱动的风格（蒸汽朋克、机械、科幻装备）风险最高，容易从「情绪表情包」退化成「状态贴纸」
- 抠图不能按亮度阈值全局判断，会白裙抠穿，必须只抠与画布边缘连通的浅色区域
- 文案单独排在图片下方空白条里，用户会认为是 PPT
- 质检要看 80×80 缩略图，不是看全尺寸大图
- 已买 Token / 已生成的图不能当质检通过，技术项只是及格线，情绪项才是基准线

## 版本说明

`docs/技能说明.md` 第五节描述的是一版更完整的处理链（`--grid` / `--captions` / `--font` / `--fill` / `--stroke` / `--precheck`），涵盖四宫格切分、抠透明底、文案压字、贴边预检。

本仓库收录的 `scripts/build_stickers.py` 是**拼版器版本**（`--src` / `--out` / `--cols` / `--cell`），负责把成品单图拼成总览图并导出清单，与 `docs/使用手册.md` 一致。

也就是说：**拼版环节开箱即用，抠图与压字环节需要按文档第四、五步自行实现**。两版接口不同，请勿混用参数。

## 授权

代码与文档：MIT。示例图片仅作效果展示，角色形象版权归原作者所有。
