# AI 前沿不定期汇总任务（任务定义）

> 本文件是**任务定义/模板**，不是一次性数据。每次执行本任务时：按「执行流程」联网调研，
> 更新下方三张数据表，并在文末「变更记录」追加一行。
> 首轮调研已于 2026-10-20 完成填表（数据截至 2026-10，来源见文末）。[ai-models.adoc](ai-models.adoc)（2026-04-29 快照）可作历史对照，其中多个旗舰已被新版本取代。

## 任务目标

不定期（建议间隔不超过 1 个月，或重大发布后随时触发）汇总 AI 前沿动态，回答三个问题：

1. 有哪些科技公司（含国别），各家有哪些大模型；
2. 各个大模型的汇总信息与核心特性；
3. 有哪些专用小模型，开源还是闭源。

## 执行流程（每次运行）

1. 读取本文件三张表与「变更记录」，确定上次数据截止日期。
2. 联网检索自截止日以来的新发布、升级、改名、下线（检索入口见「信息来源」）。
3. 逐表更新：
   - 新模型 → 新增行；
   - 版本升级/参数变化 → 修改行；
   - 下线/被替代 → 保留行并标注「已下线 / 被 X 替代」，不直接删除。
4. 在「变更记录」追加一行：日期 + 本轮变化摘要。
5. 关键结论附官方来源链接；官方公告与媒体报道分开标注。

## 表 1：科技公司与大模型版图

| 公司 | 国别（总部） | 大模型产品线（代表模型） | 备注 |
|------|------------|------------------------|------|
| OpenAI | 美国（旧金山） | GPT 系列、o 系列、Sora（视频，已停服） | 最新旗舰 GPT-5.6 家族（Sol/Terra/Luna，2026-07 GA）；GPT-5.5 已于 2026-10-14 退役 |
| Anthropic | 美国（旧金山） | Claude Opus / Sonnet / Haiku | Opus 5.5（2026-09-22）、Sonnet 5.5（09-28）、Haiku 5.5 预告中 |
| Google / DeepMind | 美国（山景城） | Gemini 系列 | Gemini 3.1 Pro（2026-02）；3.7 Flash（26-08）、3.5 Flash-Lite、3.5 Transcribe |
| Meta | 美国（门洛帕克） | Llama 4（旧）→ Muse 系列 | Muse Wonder / Wonder Full（2026-10-12）替代 Llama 品牌路线；是否延续开源未证实 |
| xAI | 美国（帕洛阿尔托） | Grok 系列 | Grok 4.7（2026-09-21）；Grok 5 训练中未发布 |
| Apple | 美国（库比蒂诺） | Apple Intelligence（端侧 ~3B） | 无自研前沿 LLM，依赖 OpenAI/Anthropic/Gemini 合作（媒体消息） |
| Amazon | 美国（西雅图） | Amazon Nova | Nova 2 系列（2025-12 re:Invent：Lite/Pro/Omni/Sonic） |
| Microsoft | 美国（雷德蒙德） | MAI 系列（自研）+ OpenAI 合作 | MAI 家族 7 款（2026-06 Build），MAI-Thinking-1 为推理旗舰 |
| NVIDIA | 美国（圣克拉拉） | Nemotron | Nemotron 3 Super（2026-03，120B 开源） |
| Cohere | 加拿大/美国（多伦多/旧金山） | Command / North / Embed / Rerank | Command A+（2026-05，Command A 系列收官作） |
| 阿里巴巴 | 中国（杭州） | 通义千问 Qwen | Qwen3.8-Max（2026-08，2.4T）+ 开源版 Qwen3.8-2.4T-A95B |
| DeepSeek（深度求索） | 中国（杭州） | V / R 系列 | V4.1 Flash（2026-09-10，1017 版更新） |
| 智谱 AI / Z.ai | 中国（北京） | GLM 系列 | GLM-5（2026-02，开源）/ GLM-5.1 / GLM-5-Turbo |
| 月之暗面 | 中国（北京） | Kimi K 系列 | Kimi K3（2026-07，2.8T） |
| 字节跳动 | 中国（北京） | 豆包 Doubao-Seed / Seedance / Seedream | Doubao Seed 2.1（2026-06） |
| 百度 | 中国（北京） | 文心 ERNIE | 文心 5.0 正式版（2026-01，2.4T 全模态） |
| 腾讯 | 中国（深圳） | 混元 Hunyuan | Hy4 preview（2026-09-21，770B） |
| 阶跃星辰 | 中国（上海） | Step 系列 / StepAudio | Step 5 Preview（2026-09-20） |
| MiniMax | 中国（上海） | M 系列 / 海螺 / Speech | MiniMax M3（2026-06，428B 开源） |
| 科大讯飞 | 中国（合肥） | 星火 Spark | 星火 X2（2026-02，全国产算力训练） |
| 快手 | 中国（北京） | 可灵 Kling（视频生成） | Kling 3.0，2026 视频生成头部 |
| Mistral AI | 法国（巴黎） | Mistral Large/Small、Codestral、Magistral | Mistral Large 3（2025-12，开源权重） |
| TII | 阿联酋（阿布扎比） | Falcon | Falcon-H1 系列（混合架构开源）、Falcon-H1R 推理版 |
| Upstage | 韩国（首尔） | Solar | Solar Pro 4（2026-08）、Solar Mini 4（35B-A3B） |
| Naver | 韩国（城南） | HyperCLOVA X | HyperCLOVA X SEED（最新版未证实） |
| Sakana AI | 日本（东京） | 研究型（进化/合并算法） | 未搜到 2026 前沿旗舰 |
| NEC | 日本（东京） | cotomi | 2026 最新版未证实 |
| Yandex | 俄罗斯（莫斯科） | YandexGPT | 2026 最新版未证实 |

收录口径：
- 覆盖美国、中国、欧洲、中东等主要 AI 力量；
- 含前沿实验室（OpenAI、Anthropic…）、云大厂（Google、Meta、阿里…）、芯片/终端厂商（Apple、华为…）;
- 只做模型、无自研模型的公司不收录（如纯 API 转售、纯应用层公司）。

## 表 2：大模型汇总信息

| 模型名 | 公司 | 最新版本 / 发布时间 | 参数规模 | 上下文长度 | 模态 | 核心特性 | 开源情况 / 许可证 | 获取方式 |
|--------|------|--------------------|---------|-----------|------|---------|------------------|---------|
| GPT-5.6（Sol / Terra / Luna） | OpenAI | 2026-07-09 GA | 未公开 | 未证实 | 文本+图像输入 | 内置 Thinking，推理/编码/Agent 强；定价 Luna $1/$6、Terra $2.5/$15、Sol $5/$30 | 闭源 | API / ChatGPT / Codex |
| Claude Opus 5.5 | Anthropic | 2026-09-22 | 未公开 | 200K（1M beta 未证实） | 多模态 | 混合推理，Agentic coding / 知识工作最强，较 Opus 5 省 40%；Sonnet 5.5（09-28）性能接近 | 闭源 | API / Claude App |
| Gemini 3.1 Pro | Google | 2026-02-19 | 未公开 | 1M | 原生多模态 | Deep Think 推理、Agent；另有 3.7 Flash、gemini-3-pro-image（Nano Banana Pro） | 闭源 | Gemini API / Vertex |
| Muse Wonder / Wonder Full | Meta | 2026-10-12 | 未公开 | 未证实 | 未证实 | 前沿级个人+职业 Agent 工作；Wonder 为轻量版（细节未证实） | 是否开源未证实 | Meta Model API |
| Llama 4 Scout / Maverick | Meta | 2025-04-05 | Scout 109B / Maverick 400B（17B 激活 MoE） | Scout 号称 10M | 原生多模态 | MoE 开源旗舰（已被 Muse 系列路线取代） | 开放权重（Llama 4 Community License，受限） | 权重下载 |
| Grok 4.7 | xAI | 2026-09-21 | 未公开 | 500K | 文本+图像输入 | 编码/知识工作强、自校验；$2/$6（<200K）；Grok 5 训练中 | 闭源 | API / X / Grok App |
| Qwen3.8-Max | 阿里 | 2026-08-03 | 2.4T MoE | 1M | 多模态 | Coding 深度突破、Cowork 协作、VL 视觉进化、可连续编程十余天 | 闭源 | 百炼 API |
| Qwen3.8-2.4T-A95B | 阿里 | 2026-08 | 2.4T 总参 / ~95B 激活 | 未证实 | 文本为主 | 千问最新旗舰开源版，稀疏 MoE + 混合注意力 | 开源（许可证未证实） | 权重下载 / 百炼 |
| DeepSeek V4.1 Flash | DeepSeek | 2026-09-10 | 552B MoE（输入激活 8B / 输出 16B） | 未证实 | 文本 | 全新 Causal-Encoder-Decoder 非对称结构、低成本、长任务「许愿式编程」 | 开源情况未证实（历代均开源） | API / 权重 |
| GLM-5 / GLM-5.1 | 智谱 | 2026-02-11 | 未公开 | 未证实 | 多模态 | Agentic Engineering 范式、智能体编程「写工程」；媒体称综合能力接近 Claude | 开源 | 权重 / bigmodel、Z.ai API |
| Kimi K3 | 月之暗面 | 2026-07-16 | 2.8T（KDA+Gated MLA、SiTU-GLU） | 1M | 原生视觉（MoonViT-V2） | 号称全球最大开源模型；开源+代码+超长上下文组合强 | 开放权重（定制许可，非 MIT） | 权重 / API |
| Doubao Seed 2.1 | 字节跳动 | 2026-06-23 | 未公开 | 未证实 | 多模态 | 真实世界复杂任务执行力、Agent；配套 Seedance 2.0 视频、Seedream 5.0 图像 | 闭源 | 火山引擎 API / 豆包、TRAE |
| 文心 ERNIE 5.0 | 百度 | 2026-01-22 正式版 | 2.4T 超稀疏 MoE | 未证实 | 原生全模态（文/图/音/视频统一建模） | 单一自回归框架统一四模态 | 闭源（ERNIE 4.5 系列开源 Apache） | API |
| 混元 Hy4 preview | 腾讯 | 2026-09-21 | 770B 总参 / 49B 激活 | 1M | 文本 | 代码/办公/科学生产力；上代 Hy3 preview（295B-A21B，快慢思考）已开源 | Hy4 开源状态未证实 | API / 权重 |
| Step 5 Preview | 阶跃星辰 | 2026-09-20 | 未公开 | 未证实 | 多模态 | 旗舰基座；StepAudio 3 语音全球领先 | 闭源（Step 3 曾开源） | API |
| MiniMax M3 | MiniMax | 2026-06-01 | 428B MoE（MSA 稀疏注意力） | 1M | 原生多模态 | 国内首个「前沿 Coding + 1M 上下文 + 原生多模态」组合的开源模型 | 开源（含商业署名/授权要求） | 权重 / API |
| Mistral Large 3 | Mistral | 2025-12-02 | MoE（细粒度） | 256K（第三方） | 多模态 | 3000 块 H200 从零训练、宽松开源权重标杆 | 开放权重（Apache 2.0） | 权重 / API |
| Command A+ | Cohere | 2026-05-20 | MoE（未公开） | 未证实 | 文本+视觉输入 | Agent / 推理、可私有化部署（Command A 系列收官） | 闭源（可私有部署） | API / 私有化 |
| Nemotron 3 Super | NVIDIA | 2026-03-11 | 120B 总参 / 12B 激活 | 未证实 | 文本 | Agent 场景 5x 吞吐、同级最快 | 开放权重 | 权重 / Bedrock |
| MAI-Thinking-1 | Microsoft | 2026-06-02 | 中等规模（未公开） | 未证实 | 文本 | 微软自研推理旗舰；另有 MAI-Code-1-Flash 编码款 | 闭源 | Azure / Copilot |
| Nova 2 Pro / Omni | Amazon | 2025-12 | 未公开 | 未证实 | Omni 为统一多模态 | 企业应用多模态、Bedrock 全球跨区推理 | 闭源 | Bedrock API |
| Solar Pro 4 | Upstage | 2026-08 | 未公开 | 未证实 | 文本 | Artificial Analysis 指数 42，比肩通用大模型 | 部分开源（Pro 3 开源，Pro 4 未证实） | API / 权重 |
| Falcon-H1R-7B | TII | 2026 | 7B | 未证实 | 文本（阿拉伯语强） | 混合注意力推理；Open Arabic 榜首 | 开放权重 | 权重下载 |
| 星火 X2 | 科大讯飞 | 2026-02-11 | 未公开 | 未证实 | 多模态 | 全国产算力训练 | 闭源 | API |

「核心特性」填写要点：推理/Thinking 能力、Agent/工具调用、多模态（图像/视频/音频）、长上下文、
代码能力、原生中文、性价比等实际差异点，避免泛泛的"性能领先"。

## 表 3：专用小模型

专用方向参考：代码补全/编辑、Embedding、Rerank、OCR/文档理解、语音识别（ASR）、
语音合成（TTS）、图像生成/编辑、视频生成、边缘端 VLM、风控/推荐等。

| 模型名 | 公司 | 专用方向 | 参数规模 | 开源/闭源 | 许可证 | 部署方式（API / 权重下载 / 端侧） |
|--------|------|---------|---------|----------|--------|--------------------------------|
| Codestral 25.08 | Mistral | 代码补全 / FIM | ~24B | 开源权重 | 非商用许可 | API / 本地 |
| Qwen3-Coder-Flash | 阿里 | 代码补全 / Agent | 30B-A3B MoE | 开源 | Apache 2.0 | 权重 / API |
| text-embedding-3-large | OpenAI | Embedding | 未公开 | 闭源 | - | API（维度可截断） |
| Gemini Embedding 2 | Google | Embedding | 未公开 | 闭源 | - | API（2026-03 基准综合第一） |
| Cohere Embed v4 | Cohere | Embedding | 未公开 | 闭源 | - | API（与 Rerank 搭配） |
| Voyage 3.5 / Multimodal 3.5 | Voyage AI | Embedding（含多模态向量） | 未公开 | 闭源 | - | API |
| jina-embeddings-v4 | Jina | Embedding（文本+图像统一） | 3.8B | 开源权重 | CC-BY-NC | 权重 / API |
| BGE-M3 / Qwen3-Embedding | 智源 BAAI / 阿里 | Embedding | 568M / 0.6-8B | 开源 | MIT / Apache 2.0 | 权重（开源检索主力） |
| Cohere Rerank 3.5 | Cohere | Rerank | 未公开 | 闭源 | - | API |
| jina-reranker-v3 | Jina | Rerank（listwise） | 597M | 开源权重 | CC-BY-NC | 权重 / API |
| Qwen3-Reranker / BGE-Reranker-v2-M3 | 阿里 / 智源 | Rerank | 0.6-8B / 568M | 开源 | Apache 2.0 / MIT | 权重（自托管首选） |
| PaddleOCR-VL | 百度 | OCR / 文档理解 | 0.9B | 开源 | Apache 2.0 | 权重 / 端侧（OmniDocBench 92.62 居首） |
| MinerU2.5 | 上海AI实验室 | OCR / 文档解析 | ~1.2B | 开源 | 开源许可 | 权重 |
| DeepSeek-OCR / dots.ocr / olmOCR | DeepSeek / rednote / AI2 | OCR | ~3B / ~3B / 7B 基座 | 开源 | MIT 等 | 权重（光学上下文压缩 / 高精度解析 / 全开放） |
| Whisper large-v3 / turbo | OpenAI | ASR | 1.55B / 809M | 开源 | MIT | 权重 / 端侧（多语言基线） |
| Qwen3-ASR | 阿里 | ASR | 0.6B / 1.7B | 开源 | Apache 2.0 | 权重 / API（30 语言 + 22 中文方言、抗噪） |
| Gemini 3.5 Transcribe | Google | ASR | 未公开 | 闭源 | - | API（2026-08 发布） |
| Paraformer / SenseVoice | 阿里 FunASR | ASR | ~220M | 开源 | 开源许可 | 权重 / 端侧（中文工业界主力） |
| Qwen3-TTS | 阿里 | TTS | 1.7B / 0.6B | 开源 | Apache 2.0 | 权重 / API（3 秒音色克隆、Voice Design） |
| CosyVoice 2 | 阿里 FunAudioLLM | TTS | ~0.5B | 开源 | 开源许可 | 权重（流式低延迟） |
| ElevenLabs v3 | ElevenLabs | TTS | 未公开 | 闭源 | - | API（90+ 语言、表现力最强，媒体评价） |
| F5-TTS | 上海交大等 | TTS | ~336M | 开源 | MIT | 权重 |
| MiniMax Speech 2.6 | MiniMax | TTS | 未公开 | 闭源 | - | API |
| FLUX.2 | Black Forest Labs | 图像生成 | 32B（未证实） | 部分开源 | dev/klein 开放权重（非商用）；Pro/Flex 闭源 | 权重 / API（2026 主流开源级图像模型） |
| SD 3.5 Large | Stability AI | 图像生成 | 8B | 开源权重 | Community License | 权重 / 端侧 |
| Seedream 5.0 | 字节跳动 | 图像生成 | 未公开 | 闭源 | - | API（豆包 / 即梦） |
| gemini-3-pro-image | Google | 图像生成 | 未公开 | 闭源 | - | API / Gemini App（2026-05 入官方目录） |
| Qwen-Image | 阿里 | 图像生成 | 20B MoE | 开源 | Apache 2.0 | 权重（开源文生图主力） |
| Hy Image 3.5 preview | 腾讯 | 图像生成 | 未公开 | 未证实 | - | API（2026-09-21 发布） |
| Veo 3.1 | Google | 视频生成 | 未公开 | 闭源 | - | API / Flow（原生同步音频） |
| Kling 3.0 | 快手 | 视频生成 | 未公开 | 闭源 | - | API / App（物理理解强） |
| Seedance 2.0 | 字节跳动 | 视频生成 | 未公开 | 闭源 | - | API（火山引擎） |
| Sora 2 | OpenAI | 视频生成 | 未公开 | 闭源 | - | 已停服（App 2026-04-26、API 2026-09-24） |
| Runway Gen-4.5 | Runway | 视频生成 | 未公开 | 闭源 | - | API |
| Hailuo 2.3 | MiniMax | 视频生成 | 未公开 | 闭源 | - | API |
| Wan 2.5 | 阿里 | 视频生成 | 未公开 | 开源 | 开源许可 | 权重 / API |
| Qwen3-VL 2B/4B/8B | 阿里 | 端侧 VLM | 2-8B | 开源 | Apache 2.0 | 权重 / 端侧（2026 端侧视觉首选） |
| Gemma 3n E2B/E4B | Google | 端侧 VLM | 2B / 4B 级 | 开放权重 | Gemma 许可 | 端侧（首个多模态端侧 Gemma） |
| Phi-4-mini / Phi-4-multimodal | Microsoft | 端侧 VLM / 指令 | 3.8B / 5.6B | 开源 | MIT | 权重 / 端侧 |
| SmolVLM 2 | Hugging Face | 端侧 VLM | 256M-2.2B | 开源 | Apache 2.0 | 权重 / 端侧（极小尺寸） |
| MiniCPM-V 4.5 | 面壁智能 | 端侧 VLM | 8B | 开源 | Apache 2.0 | 权重 / 手机端 |
| （各大厂自研风控/推荐模型） | 各大厂 | 风控 / 推荐 | - | 闭源 | - | 私有化（无公认公开旗舰） |

## 名词口径

- **开源情况**三档：
  - 开源权重 + 宽松许可（Apache-2.0 / MIT 等）；
  - 开源权重 + 受限许可（研究用途、社区许可、参数门槛限制等）；
  - 闭源（仅 API / Web 界面）。
- **大模型 vs 专用小模型**：大模型 = 通用旗舰/前沿模型（厂商定位为旗舰，通常几十 B 以上）；
  专用小模型 = 面向单一任务优化，通常 10B 以下或主打端侧/低延迟场景。
- **国别**按公司总部所在国家/地区。

## 信息来源（按优先级）

1. 官方渠道：公司 blog、model card、发布页、发布会实录；
2. 榜单/分析站：LMArena、Artificial Analysis、Hugging Face Trending、各家 eval 榜；
3. 权威媒体报道（表内标注「媒体消息」）;
4. 传闻/泄露：不进数据表，只在变更记录摘要中标注「未经证实」。

## 证据分级（2026-10-20 首轮）

- **官方确认**（公司 blog / 官方文档 / 发布页）：GPT-5.6 家族与 Sora 停服时间、Claude Opus 5.5、Gemini 3.1 Pro / 3.7 Flash、Meta Muse Wonder 官宣、Grok 4.7、Qwen3.8-Max、Qwen3-ASR/TTS/VL、DeepSeek V4.1 Flash、GLM-5、Kimi K3、豆包 Seed 2.0/2.1、混元 Hy4 preview、Step 5 Preview、Mistral Large 3、Command A+、Nemotron 3 Super、MAI 七款、Nova 2、Solar Pro 4。
- **媒体报道**（可信媒体 / 第三方，需谨慎）：Sonnet 5.5 发布日、文心 5.0 正式版发布日、星火 X2、MiniMax M3 参数、K3「全球最大开源」定性、Meta Muse 细节、Apple 依赖合作模型、HyperCLOVA X SEED。
- **未证实 / 存疑**：Muse 是否开源、Gemini 3.5 Pro（仅第三方博客提及）、MiniMax M3 Pro 是否已发布、多数闭源模型的参数与上下文长度、Gemma 4、Sakana / NEC / Yandex 2026 旗舰。

## 关键来源（2026-10-20 首轮）

- OpenAI：[Introducing GPT-5.6](https://openai.com/index/gpt-5-6/)、[Sora 停服公告](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation)、[模型退役说明](https://help.openai.com/en/articles/9624314-model-release-notes)
- Anthropic：[Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5)、[Claude Sonnet 5](https://www.anthropic.com/news/claude-sonnet-5)
- Google：[Gemini 3.1 Pro](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-1-pro/)、[2026-08 动态](https://blog.google/innovation-and-ai/technology/google-ai-updates-august-2026/)
- Meta：[Axios 报道](https://www.axios.com/2026/10/12/meta-new-ai-models-anthropic-openai)、[官宣推文](https://x.com/finkd/status/2109689305073614918)
- xAI：[Introducing Grok 4.7](https://x.ai/news/grok-4-7)、[开发者文档](https://docs.x.ai/developers/grok-4-7)
- 中国厂商：[Qwen3.8-Max](https://www.alibabacloud.com/zh/press-room/alibaba-unveils-qwen3-8-max)、[DeepSeek V4.1 Flash](https://api-docs.deepseek.com/zh-cn/news/news260910)、[智谱发布记录](https://docs.bigmodel.cn/cn/update/new-releases)、[Kimi K3](https://www.kimi.ai/blog/kimi-k3)、[Seed 2.1](https://seed.bytedance.com/zh/blog/seed2-1-officially-released-advancing-ai-productivity)、[文心 5.0](https://ernie.baidu.com/blog/zh/posts/ernie5.0/)、[Hy4 preview](https://hunyuan.tencent.com/research/hy4-preview)、[Step 5 Preview](https://www.stepfun.com/news/step-5-preview)、[MiniMax M2.7](https://www.minimax.cn/news/minimax-m27-zh)
- 其他：[Mistral 3](https://mistral.ai/news/mistral-3/)、[Command A+](https://cohere.com/blog/command-a-plus)、[Nemotron 3 Super](https://blogs.nvidia.com/blog/nemotron-3-super-agentic-ai/)、[MAI 七款模型](https://microsoft.ai/news/building-a-hillclimbing-machine-launching-seven-new-mai-models/)、[Solar Pro 4](https://www.upstage.ai/news/upstage-ai-unveils-solar-pro-4-scoring-42-on-artificial-analysis-index-to-rank)、[Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR)、[Qwen3-TTS](https://qwen.ai/blog?id=qwen3tts-0115)、[FLUX.2](https://bfl.ai/blog/flux-2)

## 变更记录

| 日期 | 摘要 | 数据来源 |
|------|------|---------|
| 2026-10-20 | 建档：创建任务模板，尚未执行首轮调研 | - |
| 2026-10-20 | 首轮调研填表：28 家公司、24 个大模型条目、42 个专用小模型条目；Sora 2 已停服；闭源模型参数/上下文官方未披露处留空或标「未证实」 | 官方渠道为主，见「关键来源」 |
