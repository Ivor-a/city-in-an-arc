# City in an Arc · 一座城的弧度

把茶山、嫩芽、茶饼和茶汤的上沿放在同一个位置。每切一刀，景别和材质都变了，观众的眼睛还停在那条弧线上。

A Codex skill for making short place portraits with arc match cuts. Includes a framing guide, 48 shot prompts, an offline renderer and two editable films.

<p align="center">
  <img src="examples/preview.gif" width="448" alt="云南与荷兰的弧线匹配剪辑，依次呈现雪山与沙丘、梯田与海堤、茶山与风车、古桥与运河桥等画面">
</p>

<p align="center">
  <a href="https://github.com/Ivor-a/city-in-an-arc/releases/download/v1.0.0/arc-duet.mp4">上下对照版</a> ·
  <a href="https://github.com/Ivor-a/city-in-an-arc/releases/download/v1.0.0/yunnan.mp4">云南</a> ·
  <a href="https://github.com/Ivor-a/city-in-an-arc/releases/download/v1.0.0/netherlands.mp4">荷兰</a> ·
  <a href="https://github.com/Ivor-a/city-in-an-arc/releases/tag/v1.0.0">下载 Skill 和工程</a>
</p>

上图为选帧预览。三支有声 MP4 各 20 秒。对照版第 12 秒，茶马古道上的马和阿姆斯特丹的自行车从两边走向桥顶。

## 做一座新城市

下载 [city-in-an-arc.zip](https://github.com/Ivor-a/city-in-an-arc/releases/download/v1.0.0/city-in-an-arc.zip)，解压后把里面的 `city-in-an-arc` 文件夹放进 `~/.codex/skills/`。也可以从源码安装。

```sh
git clone https://github.com/Ivor-a/city-in-an-arc.git
cd city-in-an-arc
mkdir -p ~/.codex/skills
cp -R city-in-an-arc ~/.codex/skills/
```

在新会话中试一句话。

> 用 $city-in-an-arc 做一支 20 秒的成都宣传片。先看盖碗茶的杯沿，再切到竹编、火锅和九眼桥。配中英字幕，给我成片和可改的分镜表。

[Skill](city-in-an-arc/SKILL.md) 负责构思、选材和剪辑。新画面和音乐可用支持参考图及首帧的视频生成工具制作，也可使用自己的素材。渲染脚本只读本地素材，无需 API 密钥。生成新素材的费用取决于所选服务。

## 先用样片跑一遍

安装 FFmpeg、Python 3.10+ 和 Pillow。在 macOS 使用宋体和 Baskerville，在 Linux 使用 Noto Serif CJK Bold 和 DejaVu Serif。也可用 `ARC_FONT_ZH`、`ARC_FONT_EN` 指定单字体文件路径。

从仓库根目录运行下面的命令。工程包包含两个片子的 48 个入片素材、两条混音和三份剪辑表，可以离线重剪。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install Pillow
curl -fL -o arc-projects.zip https://github.com/Ivor-a/city-in-an-arc/releases/download/v1.0.0/arc-projects.zip
unzip arc-projects.zip -d projects
python city-in-an-arc/scripts/render.py projects/yunnan/cut.json yunnan.mp4
python city-in-an-arc/scripts/render.py projects/netherlands/cut.json netherlands.mp4
```

要重做上下对照版，用重新编排过的荷兰镜头与云南片逐帧配对。

```sh
python city-in-an-arc/scripts/render.py projects/netherlands/paired.json paired.mp4
ffmpeg -i yunnan.mp4 -i paired.mp4 -filter_complex \
  '[0:v]scale=1088:612:flags=lanczos[y];[1:v]scale=1088:612:flags=lanczos[n];[y][n]vstack=inputs=2[stack]' \
  -map '[stack]' -map 0:a:0 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -c:a copy -movflags +faststart arc-duet.mp4
```

## 镜头怎么接

| 步骤 | 样片中的做法 |
| --- | --- |
| 构图 | 把[这张灰度图](city-in-an-arc/assets/guide.png)作为构图参考。物体的上沿从左右画高 74% 处升至正中 44% 处。 |
| 动作 | 把需要运动的画面作为首帧，固定机位，让茶烟升起来、风车转起来。其余细节镜头围绕弧顶轻推。 |
| 节奏 | 先用 1.5 秒交代环境，再用半秒左右切换细节。第 16 秒切入夜景，留四秒给片名和音乐收尾。 |
| 排字 | 后期统一叠加中英文。亮背景用深色字，暗背景用米白。剪辑表里的 `crest` 用来校正弧顶。 |

[云南分镜图](examples/yunnan.jpg) · [荷兰分镜图](examples/netherlands.jpg) · [配对预览](examples/contact.jpg) · [完整提示词](examples/prompts.json) · [云南剪辑表](examples/yunnan.json) · [荷兰剪辑表](examples/netherlands.json) · [对照版下半屏](examples/paired.json)

提示词按素材文件名索引。用 `scene` 填入图片模板，有 `motion` 的镜头再将动作填入视频模板。构图参考只提供形状，成片不叠加辅助线。

## 样片制作记录

两支片子共用 48 张 AI 底图，其中 20 张进一步生成了动态镜头。Renoise 本次实测共 1,492 积分，包括 GPT Image 2.6 Sunburst 底图 672 分、Seedance 2.5 Flash 视频 800 分、Suno V6 配乐 20 分。复用工程包渲染无需生成积分。

画面是 AI 对地方风物的创作表达。源图为 1280×720，动态素材为 854×480，两个独立版本在 1920×1080 画布上合成，24 fps。对照版为 1088×1224。字体未随工程分发。

感谢 [TommyTian 的大湾区](https://v.douyin.com/-gJtVHlPssU/)、[李进步的郴州](https://v.douyin.com/Nx8UDL29wrU/) 和 [瓢瓢的张家港](https://v.douyin.com/E5JoJE3ttlg/) 带来的灵感。样片的画面和配乐均重新制作。
