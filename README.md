# Generic Skills

> **作者**：[Zach](https://github.com/zach22-1999) ｜ 公众号「Zach的进化笔记」
>
> Learn in public！把可复用的方法论做成 AI 可以安装和执行的 skill。

![Generic Skills Cover](./assets/social/github-cover.svg)

---

## 这个仓库是什么

一个面向通用工作场景的公开 skill 仓库。

这里不放品牌私有运营资料，也不放内部工作成果；只放可以被 Claude Code、Codex、Cursor 这类 IDE 直接调用的通用 skill。

## 当前状态

**Status: Ready to Push**

发布前固定流程见：
[docs/release-gate.md](./docs/release-gate.md)

GitHub Social preview 上传说明见：
[docs/github-social-preview.md](./docs/github-social-preview.md)

---

## 推荐安装方式：让 AI 帮你装

推荐在以下 IDE 中直接用自然语言安装：

- Claude Code
- Codex
- Cursor

把下面这类话直接发给你的 AI：

```text
帮我安装 `zach-leadership-coach` 这个 skill，来源仓库是 `generic-skills`。直接装到当前工作区，并把依赖一起检查好。
```

```text
帮我安装 `zach-term-miner` 这个 skill，来源仓库是 `generic-skills`。直接装到当前工作区，并把依赖一起检查好。
```

```text
帮我安装 `zach-workspace-doctor` 这个 skill，来源仓库是 `generic-skills`。直接装到全局或当前工作区，并把依赖一起检查好。
```

手动安装仍然保留，但只作为降级方案：
[docs/manual-install.md](./docs/manual-install.md)

---

## 当前 Skills

| Skill | 解决什么问题 | 状态 |
|---|---|---|
| [zach-leadership-coach](./skills/zach-leadership-coach/README.md) | 用亚马逊领导力原则做决策、复盘、自检和沟通教练 | Ready |
| [zach-term-miner](./skills/zach-term-miner/README.md) | 术语挖掘：做任务前先弄清 AI 听得懂的专业术语，并给出「大白话 → 术语版」prompt 对照 | Ready |
| [zach-workspace-doctor](./skills/zach-workspace-doctor/README.md) | 工作区体检与减法：跨 Agent 只读盘点 `CLAUDE.md`/`AGENTS.md`、MCP 与 Skill 负担，8 维度打分并按实际目录瘦身 | Ready |
| [zach-md-html](./skills/zach-md-html/README.md) | 旧版 Markdown→HTML 机械转换兼容器；不再承担日常报告生成 | Deprecated |

---

## 仓库边界

这个仓库只接收：

- 通用型思维与教练类 skill
- 通用型文档转换、发布和知识工作流 skill
- 不依赖品牌私有数据的能力
- 可以公开分发的参考资料和示例

这个仓库不接收：

- 亚马逊品牌私有运营资料
- 内部客户资料、真实店铺数据、飞书身份、密钥
- 领星 MCP、固定出口网关和服务器运维内容

---

## 关于作者

关注「**Zach的进化笔记**」，获取 AI x 跨境电商的实战经验、工具和方法论：

<img src="./assets/traffic/wechat-official-account.jpg" width="200" alt="公众号二维码" />

扫码加入交流群，一起交流 AI + 跨境电商的实战玩法：

<img src="./assets/traffic/wechat-group.jpeg" width="200" alt="交流群二维码" />

---

## License

MIT
