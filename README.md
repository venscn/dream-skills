<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="Dream Skills：把创造力转成可执行、可校验的 Agent 工作流">
</p>

`dream-skills` 是一个跨领域创造工作的 Agent Skill 集合。这里不收集宽泛的提示词，而是把影视、UI、游戏、工业设计及其他创造活动中的专业判断，整理成可复用流程、明确交付契约和可运行质量门。

仓库不由当前 Skill 的题材定义。AI 视频分镜只是第一个已发布成果；未来可以继续容纳界面设计、游戏世界与关卡、工业产品与实体对象、声音、叙事及其他创造方向。

## 收录范围

| 领域 | 可编码的创造工作 | 当前状态 |
| --- | --- | --- |
| 影视与视频 | 剧本、分镜、镜头、表演、声音、剪辑与生成工作流 | **已有 1 个 Skill** |
| UI 与产品设计 | 信息架构、交互流程、视觉系统、原型与设计交付 | 可收录，尚无 Skill |
| 游戏与互动体验 | 世界观、玩法、关卡、任务、角色、叙事与资产生产 | 可收录，尚无 Skill |
| 工业与实体设计 | 产品定义、形态、结构、材料、制造约束与可视化 | 可收录，尚无 Skill |
| 其他创造方向 | 品牌、平面、空间、声音、写作及跨媒介工作 | 可收录，尚无 Skill |

“可收录”表示仓库边界，不代表尚未发布的能力已经存在。每个方向只有在出现完整 Skill、说明文档和验证证据后，才会进入可用目录。

## 当前可用 Skill

| Skill | 把什么变成什么 | 生产级约束 | 验证 |
| --- | --- | --- | --- |
| [`designing-ai-video-storyboards`](./docs/skills/designing-ai-video-storyboards.md) | 小说片段、剧本、大纲或口播文案 → AI 视频分镜包 | 稳定资产 ID、首尾状态、连续性、声画策略、逐镜提示、剪辑 handoff | 20 项单元测试 + JSON 校验器 |

它不是一句“帮我写分镜”的提示词。包内包含：

```text
story intent
    ↓
asset registry ── character / location / prop / audio
    ↓
main shots + connective shots
    ↓
generatable micro-beats ── start state / end state / continuity lock
    ↓
picture timeline + audio timeline + edit handoff
    ↓
storyboard-package.json ── validate ── human-readable deliverables
```

## 先用起来

克隆仓库并复制需要的 Skill：

```powershell
git clone https://github.com/venscn/dream-skills.git
Copy-Item -Recurse -Force `
  .\dream-skills\skills\designing-ai-video-storyboards `
  "$env:USERPROFILE\.codex\skills\designing-ai-video-storyboards"
```

重新启动 Codex，然后直接调用：

```text
使用 $designing-ai-video-storyboards，把这份短剧剧本转换为可生成、可拼接、可校验的 AI 视频分镜包。
```

完整使用说明见 [AI 视频分镜设计文档](./docs/skills/designing-ai-video-storyboards.md)。

## 已发布 Skill

### AI 视频分镜设计

面向 AI 电影、短剧、漫剧、口播、广告和知识视频。它会：

- 把缺失信息诚实标为 `unknown` 或 `provisional`；
- 建立角色、场景、道具和声音的稳定资产 registry；
- 先提炼不可缺少的主镜，再补动作、空间、反应与因果缺口；
- 把长场景切成生成器可完成的视觉微节拍；
- 记录每镜的首尾状态、连续性锁、提示词、风险与回退；
- 在 `audio-first`、`clip-native`、`hybrid`、`reference-performance` 中选择声画策略；
- 用机器 JSON 约束人读分镜、提示词包、生成队列和剪辑交接。

关键入口：

- [Skill 主文件](./skills/designing-ai-video-storyboards/SKILL.md)
- [JSON 生产契约](./skills/designing-ai-video-storyboards/references/production-contract.md)
- [分镜方法](./skills/designing-ai-video-storyboards/references/storyboard-methods.md)
- [平台与声音策略](./skills/designing-ai-video-storyboards/references/platform-and-audio-strategies.md)
- [分镜包校验器](./skills/designing-ai-video-storyboards/scripts/validate_storyboard_package.py)

## 验证

运行当前 Skill 的完整测试：

```powershell
python -B skills/designing-ai-video-storyboards/scripts/test_validate_storyboard_package.py
```

校验一份实际分镜包：

```powershell
python skills/designing-ai-video-storyboards/scripts/validate_storyboard_package.py storyboard-package.json
```

GitHub Actions 会在推送和 Pull Request 时重复运行测试，并检查必要文件与本地编辑器状态是否误入仓库。

## 设计边界

- 仓库服务所有可被明确描述、复用和验证的创造工作，不局限于影视或 AI 视频。
- Skill 负责创造环节的决策流程与交付契约，不等于第三方生成平台本身。
- 模型单镜时长、参考图数量、原生音频、口型和并发能力会变化，必须在执行当天重新核验。
- 仓库不会包含私有素材、生成媒体、编辑器状态或平台凭据。
- 人读文档用于理解与使用，`SKILL.md` 和机器契约才是执行事实源。

## 扩展这个集合

新的 Skill 放在 `skills/<skill-name>/`，并在 `docs/skills/<skill-name>.md` 提供面向人的说明。顶层保持扁平，领域归属通过目录索引和文档表达；只有同一领域积累到需要独立导航时，才引入更深分类。提交前请阅读 [贡献指南](./CONTRIBUTING.md)，为可执行逻辑补充聚焦测试，并把验证命令接入现有工作流。

## License

[MIT](./LICENSE) © 2026 venscn
