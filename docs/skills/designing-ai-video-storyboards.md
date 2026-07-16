# AI 视频分镜设计

`designing-ai-video-storyboards` 是一套面向 AI 电影、短剧、漫剧、口播、广告和知识视频的生产型 Skill。它把已有剧本、故事大纲、世界观或口播文案转换成可生成、可拼接、可校验的分镜生产包。

## 它解决什么问题

普通分镜说明往往能描述画面，却难以直接进入 AI 视频流水线：角色与道具没有稳定引用，前后镜状态对不上，单镜动作超过模型能力，声音只有想法没有时码，最终表格与机器数据还会各自演化。

这个 Skill 用一份 `storyboard-package.json` 作为机器事实源，并把故事任务、资产、镜头、声音和剪辑交接连接成同一个契约。

## 适合的输入

- 小说片段、剧本、故事大纲或世界观设定；
- 口播文案、广告脚本、知识内容；
- 已有角色、场景、道具和声音资产；
- 成片时长、画幅、帧率、发布渠道与目标生成环境。

缺失信息不会被伪装成已确认事实：未知项标记为 `unknown`，可逆推测标记为 `provisional`。

## 主要产出

- 稳定 ID 与版本化的角色、场景、道具、声音资产表；
- 主镜、连接镜和单一可见变化的可生成微镜头；
- 每镜首状态、末状态、连续性锁和跨镜 handoff；
- 图像提示、视频提示、负面约束、风险与失败回退；
- 对白、环境声、音乐、音效以及 J-cut / L-cut 的绝对时间线；
- 可校验的 `storyboard-package.json`，以及由它派生的人读分镜表和生成队列。

## 声画策略

Skill 会按内容和已核验能力选择一个主模式：

| 模式 | 适合场景 | 核心约束 |
| --- | --- | --- |
| `audio-first` | 口播、对白、歌曲、强节拍内容 | 先锁定声音主时钟，再按时码切镜 |
| `clip-native` | 动作与原生声音高度耦合的短镜头 | 必须验证模型能力，并保留可替换分轨 |
| `hybrid` | 需要稳定人声/音乐，同时保留逐镜声音灵感 | 人声与音乐统一，环境声和动作音可逐镜生成 |
| `reference-performance` | 角色表演、口型、动作、场景气氛或道具演示需要复用 | 先制作带声参考片段，再声明允许继承的维度 |

## 工作流

1. 锁定成片规格与生成器能力，未核验项保留为假设。
2. 建立最小资产 registry，固定跨镜身份与版本。
3. 用删除测试提炼不可缺少的主镜，只为明确缺口补连接镜。
4. 设计观众接收顺序、关系轴、景别、焦点与动势。
5. 选择声音主时钟，并把声音写进主时间线。
6. 将场景切成模型可完成的视觉微节拍。
7. 先做关键帧或低成本 animatic，优先测试高风险镜头。
8. 生成 JSON，运行校验器，修复错误后再派生人读交付物。

## 安装

将 Skill 目录复制到个人 Codex skills 目录：

```powershell
git clone https://github.com/venscn/dream-skills.git
Copy-Item -Recurse -Force `
  .\dream-skills\skills\designing-ai-video-storyboards `
  "$env:USERPROFILE\.codex\skills\designing-ai-video-storyboards"
```

重新启动 Codex 后，在任务中明确调用：

```text
使用 $designing-ai-video-storyboards，把这份 60 秒悬疑短剧剧本转换为可生成、可拼接、可校验的 AI 视频分镜包。
```

## 校验分镜包

```powershell
python skills/designing-ai-video-storyboards/scripts/validate_storyboard_package.py storyboard-package.json
```

校验器会检查必需顶层字段、总时长与单镜上限、资产引用、首尾状态、连续性、handoff、声音层、绝对时码以及 J-cut / L-cut 是否真实跨越切点。

运行 Skill 自身的 20 项测试：

```powershell
python -B skills/designing-ai-video-storyboards/scripts/test_validate_storyboard_package.py
```

## 边界

这个 Skill 负责分镜设计与生产契约，不会单独调用第三方平台生成图像或视频，也不会自动制作最终配音、音乐、混音、剪辑和调色。平台与模型能力变化很快，单镜时长、参考输入、原生音频、口型和并发能力必须在实际执行当天重新核验。

## 包内文件

- [`SKILL.md`](../../skills/designing-ai-video-storyboards/SKILL.md)：触发条件、完整工作流与质量门；
- [`production-contract.md`](../../skills/designing-ai-video-storyboards/references/production-contract.md)：JSON 生产契约与最小示例；
- [`storyboard-methods.md`](../../skills/designing-ai-video-storyboards/references/storyboard-methods.md)：八类分镜方法；
- [`platform-and-audio-strategies.md`](../../skills/designing-ai-video-storyboards/references/platform-and-audio-strategies.md)：平台能力核验与声画策略；
- [`validate_storyboard_package.py`](../../skills/designing-ai-video-storyboards/scripts/validate_storyboard_package.py)：无第三方依赖的校验器。
