# `storyboard-package.json` 生产契约

## 目录

- [使用规则](#使用规则)
- [顶层字段](#顶层字段)
- [项目、能力与声音策略字段](#项目能力与声音策略字段)
- [资产字段](#资产字段)
- [镜头字段](#镜头字段)
- [结构化音频层字段](#结构化音频层字段)
- [剪辑与跨切约束](#剪辑与跨切约束)
- [状态、继承与语义一致性约束](#状态继承与语义一致性约束)
- [完整最小示例](#完整最小示例)

## 使用规则

1. 把 JSON 作为机器事实源，并从 JSON 派生人读分镜表、提示词包、生成队列和剪辑表。
2. 严格保留本页列出的必需字段名与类型；可添加字段，但不要改变校验器所需字段的类型。
3. 使用 UTF-8 编码保存文件，并运行：

```powershell
python scripts/validate_storyboard_package.py storyboard-package.json
```

4. 只在校验输出 `PASS` 且语义一致性门通过后进入批量生成。

## 顶层字段

| 字段 | 严格类型 | 要求 |
|---|---|---|
| `project` | object | 提供目标时长与容差。 |
| `generator_capabilities` | object | 提供单段最大时长。 |
| `sound_strategy` | object | 提供声音模式、时码状态和全局 bus。 |
| `assets` | array | 登记全部可引用资产。 |
| `shots` | array | 按播放顺序登记镜头。 |

## 项目、能力与声音策略字段

| 路径 | 严格类型 | 校验要求 |
|---|---|---|
| `project.target_duration_s` | number | 必需；不要使用字符串。 |
| `project.duration_tolerance_s` | number | 必需；允许的总时长误差。 |
| `generator_capabilities.max_clip_duration_s` | number | 必需；每镜 `duration_s` 不得超过它。 |
| `sound_strategy.mode` | string | 必需；只使用 `audio-first`、`clip-native`、`hybrid` 或 `reference-performance`。 |
| `sound_strategy.timing_status` | string | 必需；只使用 `provisional`、`locked` 或 `verified`。 |
| `sound_strategy.global_buses` | array of asset ID strings | 必需；每个 ID 必须存在于 `assets`。允许空数组。 |

让 `provisional` 表示时码仍可改，让 `locked` 表示干读与时间码已锁定，让 `verified` 表示已完成有声预演或成片核验。使用 `audio-first` 时，未完成 dry-read、停顿、重音和落点核对前，只能使用 `provisional`。

把跨全片继承的环境床、音乐母线或统一人声登记到 `global_buses`；不要为了表达继承而在每镜重复相同音频层。

## 资产字段

为每项资产提供以下字段：

| 路径 | 严格类型 | 校验要求 |
|---|---|---|
| `assets[].id` | non-empty string | 必需且全局唯一；使用稳定命名空间 ID。 |
| `assets[].type` | non-empty string | 必需；使用 `character`、`location`、`prop`、`audio` 或项目定义类型。 |
| `assets[].status` | non-empty string | 必需；优先使用 `provisional`、`approved`、`deprecated`。 |
| `assets[].version` | non-empty string | 必需；使用可追溯版本，如 `v1`。 |

把资产的外观锚点、文件、声音特征和继承限制作为可选字段添加；不要改变四个必需字段。

## 镜头字段

为每个镜头提供以下字段：

| 路径 | 严格类型 | 校验要求 |
|---|---|---|
| `shots[].id` | non-empty string | 必需且全局唯一。 |
| `shots[].duration_s` | positive number | 必需；累计时长必须落在项目容差内，单镜不得超过生成上限。 |
| `shots[].story_function` | non-empty string | 必需；写明此镜不可替代的故事任务。 |
| `shots[].asset_refs` | array of strings | 必需；每个值必须匹配一个 `assets[].id`。 |
| `shots[].continuity_lock` | non-empty object | 必需且至少包含一项；锁定本镜不可漂移的身份、方向、空间或状态。 |
| `shots[].start_state` | non-empty object | 必需且至少包含一项；记录本镜起始状态。 |
| `shots[].end_state` | non-empty object | 必需且至少包含一项；记录本镜结束状态。 |
| `shots[].generation` | object | 必需；提供生成策略和提示词。 |
| `shots[].generation.strategy` | non-empty string | 必需；如 `image_to_video` 或 `multimodal_video`。 |
| `shots[].generation.image_prompt` | non-empty string | 必需；描述并符合 `start_state`。 |
| `shots[].generation.video_prompt` | non-empty string | 必需；描述镜内变化并明确抵达 `end_state`。 |
| `shots[].generation.negative_constraints` | array | 必需；允许空数组，但优先列出具体禁止漂移项。 |
| `shots[].audio` | object | 必需；描述本镜局部声音。 |
| `shots[].audio.layers` | non-empty array of objects | 必需且至少包含一项结构化音频层。 |
| `shots[].edit` | object | 必需；描述时间位置和转场。 |
| `shots[].edit.in` | number | 必需；镜头在主时间线的入点。 |
| `shots[].edit.out` | number | 必需；镜头在主时间线的出点。 |
| `shots[].edit.transition` | non-empty string | 必需；如 `hard_cut`、`j_cut`、`l_cut`、`dissolve`。 |
| `shots[].handoff` | object | 必需；描述与紧邻前镜的继承和变化。 |
| `shots[].handoff.inherits_from` | string or null | 首镜必须为 `null`；后续镜必须等于紧邻前一镜 ID。 |
| `shots[].handoff.changes_from_previous` | array | 必需；只记录前一镜 `end_state` 到本镜 `start_state` 的跨切差异，首镜允许空数组。禁止记录本镜内部变化。 |

把 `risk` 和 `fallback` 作为生产必需的扩展字段加入高风险镜头；当前校验器允许但不强制它们。

## 结构化音频层字段

为 `shots[].audio.layers[]` 的每个对象提供以下字段：

| 路径 | 严格类型 | 校验要求 |
|---|---|---|
| `kind` | non-empty string | 必需；如 `voice`、`ambience`、`sfx`、`music` 或 `silence`。 |
| `asset_ref` | string or null | 必需；只有 `kind: silence` 允许为 `null`。 |
| `status` | string | 必需；只使用 `temp`、`candidate`、`approved` 或 `locked`。 |
| `timeline_in` | number | 必需；使用绝对主时间线，不要使用镜内相对时间。 |
| `timeline_out` | number | 必需；使用绝对主时间线，且必须大于 `timeline_in`。 |
| `cross_cut` | string | 必需；只使用 `none`、`j-cut`、`l-cut` 或 `bridge`。 |

让每个非空 `asset_ref` 同时存在于全局 `assets` 和该镜 `asset_refs`。把跨全片 bus 只登记在 `sound_strategy.global_buses`，不要把它重复到每镜 `audio.layers`。

## 剪辑与跨切约束

1. 按 `shots` 数组顺序排列镜头，并让各镜 `edit.in` 非递减。
2. 让每镜 `edit.out` 严格大于 `edit.in`。
3. 让每镜 `edit.out - edit.in` 等于该镜 `duration_s`；只允许 `1e-6` 以内的浮点误差。
4. 让 `edit.transition: j_cut` 至少对应一层 `cross_cut: j-cut`，并满足 `timeline_in < edit.in < timeline_out`。
5. 让 `edit.transition: l_cut` 至少对应一层 `cross_cut: l-cut`，并满足 `timeline_in < edit.out < timeline_out`。
6. 使用绝对主时间线表达跨界声音，不要通过倒置时间码或镜内相对时间伪造重叠。

## 状态、继承与语义一致性约束

1. 让上一镜 `end_state` 与下一镜 `start_state` 对齐，或在 `handoff.changes_from_previous` 中明确解释跨切时新增、消失与改变的状态。
2. 把角色位置、朝向、服装、道具持有、场景锚点、天气、光线和损坏状态中的必要项写入 `continuity_lock`。
3. 把镜内发生的变化写入 `start_state` 和 `end_state`；不要把可变化状态误锁为永久不变。
4. 让首镜 `handoff.inherits_from` 为 `null`，并让每个后续镜只继承紧邻前一镜 ID。
5. 计算 handoff 时只做一次双端比较：`previous.end_state` 对 `current.start_state`。不要读取 `current.end_state`，也不要把当前镜的动作终点写入 `changes_from_previous`；那属于当前镜的 `video_prompt`。若两端某项相同，就不要为它声明变化。
6. 让 `image_prompt` 与 `start_state` 一致，且不提前发生镜内动作。
7. 让 `video_prompt` 执行镜内变化并抵达 `end_state`，不要只描述氛围或风格。
8. 按 `project → assets → shots → 人读派生物` 逐层核对；让人读表只呈现 JSON 已声明事件，不要自行增加动作、资产或声音。
9. 为高风险镜头提供可执行回退，例如拆镜、改插入镜、改后期叠字、减小运动或换参考输入。
10. 对 `story_function`、状态、提示词、风险和回退中的可听事件做反向索引：除 `global_buses` 外，每条声音都必须有全局音频资产、本镜 `asset_refs` 和带绝对时间码的 `audio.layers`；没有登记的声音不得作为表演触发或回退条件。逐条确认声音宣告的开启、关闭、撞击、破裂等事件与对应 `start_state → end_state` 或跨镜 handoff 在同一主时间点发生；存在多个相似声源时必须使用不同 ID 和无歧义名称。

## 完整最小示例

复制以下内容保存为 `storyboard-package.json`；直接使用现有校验器验证。

```json
{
  "project": {
    "title": "雨夜屋顶短片",
    "format": "AI short film",
    "aspect_ratio": "9:16",
    "target_duration_s": 10,
    "duration_tolerance_s": 0.5
  },
  "generator_capabilities": {
    "max_clip_duration_s": 6,
    "native_audio": "unknown",
    "assumptions": [
      "使用短单一动作",
      "文字在后期合成"
    ]
  },
  "sound_strategy": {
    "mode": "hybrid",
    "timing_status": "locked",
    "global_buses": [
      "audio.ambience.rain.v1"
    ],
    "timing_evidence": "已完成对白干读和10秒有声预演",
    "replacement_policy": "把逐镜原生音频视为可替换层"
  },
  "assets": [
    {
      "id": "character.hero",
      "type": "character",
      "status": "approved",
      "version": "v1"
    },
    {
      "id": "location.rooftop",
      "type": "location",
      "status": "approved",
      "version": "v1"
    },
    {
      "id": "prop.red-envelope",
      "type": "prop",
      "status": "approved",
      "version": "v1"
    },
    {
      "id": "audio.ambience.rain.v1",
      "type": "audio",
      "status": "approved",
      "version": "v1"
    },
    {
      "id": "audio.voice.hero.v1",
      "type": "audio",
      "status": "approved",
      "version": "v1"
    },
    {
      "id": "audio.sfx.door-buzz.v1",
      "type": "audio",
      "status": "approved",
      "version": "v1"
    }
  ],
  "shots": [
    {
      "id": "shot.001",
      "duration_s": 5,
      "story_function": "建立雨夜屋顶、主角和必须送出的红信封",
      "asset_refs": [
        "character.hero",
        "location.rooftop",
        "prop.red-envelope",
        "audio.voice.hero.v1"
      ],
      "continuity_lock": {
        "hero_costume": "black raincoat v1",
        "screen_direction": "left_to_right",
        "prop_hand": "right",
        "weather": "heavy rain"
      },
      "start_state": {
        "hero_position": "frame_left",
        "prop_state": "held_closed_in_right_hand",
        "gaze": "frame_right",
        "motion_vector": "still"
      },
      "end_state": {
        "hero_position": "frame_center",
        "prop_state": "held_closed_in_right_hand",
        "gaze": "frame_right",
        "motion_vector": "left_to_right_then_stop"
      },
      "generation": {
        "strategy": "image_to_video",
        "image_prompt": "竖屏中景，黑色雨衣主角静止在雨夜屋顶画面左侧，右手紧握闭合红信封，视线朝画面右侧",
        "video_prompt": "主角从画面左侧向右走到中央，右手始终握住闭合红信封，视线保持朝右，结尾在中央停住",
        "negative_constraints": [
          "不要改变脸、雨衣或红信封",
          "不要反转屏幕方向",
          "不要生成可读文字"
        ]
      },
      "audio": {
        "layers": [
          {
            "kind": "voice",
            "asset_ref": "audio.voice.hero.v1",
            "status": "locked",
            "timeline_in": 1,
            "timeline_out": 5.5,
            "cross_cut": "l-cut"
          }
        ]
      },
      "edit": {
        "in": 0,
        "out": 5,
        "transition": "l_cut"
      },
      "handoff": {
        "inherits_from": null,
        "changes_from_previous": []
      },
      "risk": [
        "手部可能变形",
        "信封可能漂移"
      ],
      "fallback": "缩短走路动作并切入信封特写"
    },
    {
      "id": "shot.002",
      "duration_s": 5,
      "story_function": "让主角抵达交付方向并用门铃声预置下一场",
      "asset_refs": [
        "character.hero",
        "location.rooftop",
        "prop.red-envelope",
        "audio.sfx.door-buzz.v1"
      ],
      "continuity_lock": {
        "hero_costume": "black raincoat v1",
        "screen_direction": "left_to_right",
        "prop_hand": "right",
        "weather": "heavy rain"
      },
      "start_state": {
        "hero_position": "frame_center",
        "prop_state": "held_closed_in_right_hand",
        "gaze": "frame_right",
        "motion_vector": "still"
      },
      "end_state": {
        "hero_position": "frame_right",
        "prop_state": "held_closed_in_right_hand",
        "gaze": "offscreen_right",
        "motion_vector": "left_to_right_then_stop"
      },
      "generation": {
        "strategy": "image_to_video",
        "image_prompt": "竖屏近景，黑色雨衣主角静止在画面中央，右手红信封贴近胸口，视线朝画面右侧",
        "video_prompt": "主角从中央向画面右侧靠近一步，右手保持红信封贴近胸口，视线移向画外右侧，结尾在画面右侧停住",
        "negative_constraints": [
          "不要改变脸、雨衣或红信封",
          "不要让信封换手",
          "不要生成第二个人"
        ]
      },
      "audio": {
        "layers": [
          {
            "kind": "sfx",
            "asset_ref": "audio.sfx.door-buzz.v1",
            "status": "approved",
            "timeline_in": 4.5,
            "timeline_out": 6,
            "cross_cut": "j-cut"
          }
        ]
      },
      "edit": {
        "in": 5,
        "out": 10,
        "transition": "j_cut"
      },
      "handoff": {
        "inherits_from": "shot.001",
        "changes_from_previous": [
          "motion_vector: left_to_right_then_stop -> still"
        ]
      },
      "risk": [
        "轻推镜可能造成面部漂移"
      ],
      "fallback": "改用静态近景并在后期添加数字推近"
    }
  ]
}
```
