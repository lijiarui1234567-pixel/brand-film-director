# Brand Film Director · 品牌宣传片导演

面向 Codex / AI Agent 的可复用宣传片创作 Skill。让真实照片、实拍素材、动态图形与品牌标识共同构成视听叙事，而不是把照片简单排列成 PPT。

[English summary](#english-summary) · [Skill](brand-film-director/SKILL.md) · [制作手册](brand-film-director/references/production.md)

## 适用场景

- 企业品牌片、校园及研学宣传片、活动回顾、产品推广。
- 把真实合照、建筑和设备等素材组织成连续的画面逻辑。
- 根据真实信息设计人物、景物、文字、空间运动和转场。
- 对现有已认可的片段进行定向修改，避免无意改动原有画面或声音。

本项目从实际宣传片制作与迭代中提炼方法，强调真实素材保真、每镜一项清晰信息、视觉关系、配乐和渲染验收。它不是用于复制某一部影片的固定模板，也不是视频生成大模型。

## 动效脚本示例

![4 秒文字聚合测试的连续关键帧](examples/assembly-contact.jpg)

[下载 4 秒无声测试片](examples/assembly-proof.mp4)。该样片使用程序生成的虚构图块，只验证可执行的图片聚合与导出能力，不代表完整品牌宣传片的艺术水准。

## 建议搭配 Cinetic

创作体验参考了 [Cinetic](https://github.com/Leonxlnx/cinetic) 的 Cinetic Studio 动效导演工作流。Cinetic 是 Leonxlnx 维护的独立 MIT 开源项目。本仓库不是其官方项目、分支或重新发布，没有打包 Cinetic 源码；它是将实际宣传片创作经验、可独立运行的辅助脚本和验收流程组织成的 Skill。已有 Cinetic 可以配合使用，亦可与其他渲染工具配合。

Cinetic 官方项目地址：https://github.com/Leonxlnx/cinetic

## 安装与使用

要求 Python 3.10+、FFmpeg、ffprobe，以及适合目标语言的字体。脚本用 NumPy、Skia 和 OpenCV，不要求任何第三方付费 API。安装 Cinetic 并非必选。

macOS / Linux:

```bash
git clone https://github.com/lijiarui1234567-pixel/brand-film-director.git
cd brand-film-director
mkdir -p ~/.codex/skills
cp -R brand-film-director ~/.codex/skills/
cd ~/.codex/skills/brand-film-director
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
git clone https://github.com/lijiarui1234567-pixel/brand-film-director.git
Set-Location brand-film-director
New-Item -ItemType Directory -Force "$HOME/.codex/skills" | Out-Null
Copy-Item -Recurse brand-film-director "$HOME/.codex/skills"
Set-Location "$HOME/.codex/skills/brand-film-director"
py -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

在新 Codex 对话中输入：

```text
使用 $brand-film-director。检查我提供的真实素材和品牌资料，根据传播目标独立设计分镜、连续转场和配乐，先制作关键效果小样，验证后完成成片及可编辑工程。
```

## 工具说明

- `media_audit.py assets`：检查图片尺寸和可能的低清风险。
- `assemble_title.py`：根据文字或透明标志图像生成图片聚合动画，支持自定义素材目录、画幅、尺寸、字体、时长。
- `media_audit.py video`：核对输出视频的编码、画幅、帧率、时长和帧数。
- `media_audit.py compare`：比对编码整轨，或者比对指定时间范围的解码画面/声音（例如只修改音乐后核对完整视频轨）。

```bash
python scripts/media_audit.py assets ./assets
python scripts/assemble_title.py --text CREATE --output proof.mp4
python scripts/media_audit.py video proof.mp4
python scripts/media_audit.py compare original.mp4 revised.mp4 --stream video
```

完整制作规则和例子见 [production.md](brand-film-director/references/production.md)。已在 Apple Silicon Mac 上通过基础渲染、素材检查、相同与差异比对测试。尚未验证所有操作系统及完整新项目制作质量。不要用技术自检替代艺术验收。

## English summary

Brand Film Director is a workflow skill for cinematic promotional films using genuine source media, coherent visual storytelling, motion graphics, and careful sound continuity. It includes a standalone photo-tile title assembly renderer and media quality / revision-check tools. It pairs well with the independent Cinetic project but does not bundle Cinetic code or any client footage.

## License

MIT. Third-party dependencies and Cinetic remain subject to their respective licenses. The included proof media is synthetic and silent; no client materials or original commercial video assets are included.
