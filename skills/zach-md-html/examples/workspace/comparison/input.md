# Agent 框架选型：Claude Agent SDK vs LangChain vs 自建

> 我们要为内部一组 AI 助手选一个 agent 框架。三个候选放台面上对比，每个都跑过 demo，每个都有优缺点。这份对比给团队拍板用。

## 方案 A · Claude Agent SDK

**定调**：Anthropic 官方栈，深度集成 Claude 模型 + tool use + 子 agent 编排。

- 开发速度：⭐⭐⭐⭐⭐ 半天能跑起来一个完整 agent
- 灵活性：⭐⭐⭐⭐ 提供原语，组合自由
- 学习成本：⭐⭐⭐⭐ 文档清晰，概念少（一个 SDK + tool use 约定）
- 社区生态：⭐⭐⭐ 官方 + 内部用户群，第三方插件少
- 生产就绪：⭐⭐⭐⭐ 内置 prompt caching / streaming / tool retry
- 长期可维护：⭐⭐⭐⭐⭐ Anthropic 自己用，长期支持

**适合**：纯 Claude 模型场景；希望少配置多产出；和 Anthropic 生态一起走。

**不适合**：要做 multi-provider 路由；要对底层 prompt 流程做大量自定义。

## 方案 B · LangChain

**定调**：开源 multi-provider 框架，组件多、社区大、模式成熟。

- 开发速度：⭐⭐⭐ 上手慢，但有现成的 chain 可以借
- 灵活性：⭐⭐⭐⭐⭐ 几乎任何组件都能换
- 学习成本：⭐⭐ 抽象层多，调试链路长
- 社区生态：⭐⭐⭐⭐⭐ 第三方插件、教程、模板最全
- 生产就绪：⭐⭐⭐ 取决于具体组件，新版本 breaking change 多
- 长期可维护：⭐⭐⭐ API 迭代频繁，旧代码经常要重写

**适合**：跨 provider；需要丰富现成组件；团队已有 LangChain 经验。

**不适合**：单 provider 场景下属于过度工程；要求 API 长期稳定的核心产品。

## 方案 C · 自建（Vanilla SDK + 内部框架）

**定调**：直接用 Anthropic 官方 SDK（或对应 provider SDK），自己写薄薄一层封装。

- 开发速度：⭐⭐ 前期慢，要造一些轮子
- 灵活性：⭐⭐⭐⭐⭐ 完全可控
- 学习成本：⭐ 学曲线最陡，要懂底层
- 社区生态：⭐ 完全自己负责
- 生产就绪：⭐⭐⭐ 取决于自建的工程功夫
- 长期可维护：⭐⭐⭐⭐ 你写的代码你最懂

**适合**：核心业务，框架就是产品的一部分；团队 senior 多；性能或安全有特殊要求。

**不适合**：小团队、上线压力大、agent 不是核心差异化。

## 推荐方案

**A · Claude Agent SDK**。

理由：

1. **我们的核心场景就是 Claude 模型**——主要 8 成业务用 Sonnet 4.6 / Opus 4.7，没有 multi-provider 需求
2. **生产就绪 + 长期支持**比"灵活性"更重要——我们不是研究团队，是要交付产品
3. **学习成本低**让团队半天上手，不用花两周教 LangChain 抽象
4. **prompt caching / tool retry** 等关键能力官方内置，自己实现要踩坑

LangChain 留作"如果未来有跨 provider 需求"的备选。自建当前不必——团队 senior 数量不够撑住自建框架的工程债务。
