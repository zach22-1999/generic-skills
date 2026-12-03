# zach-workspace-doctor · AI 工作区体检与减法诊断

> 每次 AI 犯错就往 `CLAUDE.md`、`AGENTS.md` 里补一段话，看到 MCP 和 Skill 就往里塞——半年下来攒出的往往不是壁垒，而是把新模型捆成傻子的陈年补丁。这个 skill 帮你先做一次只读摸底，把过时包袱砍掉，把核心红线和脚本留住。

面向单 Agent 与多 Agent 重度用户（Claude Code / Codex / Antigravity / Cursor / Windsurf / Kiro 等通用），不预设行业，更不会拿一套死板的「1、2、3、4 多层目录模板」把你的电脑塞得更满——你电脑里实际装了哪几个工具、有几个真实目录，它就按你的真实长相开减法方子。

## 推荐安装方式：让 AI 帮你装

推荐在以下 IDE / CLI 中直接用自然语言安装：

- Claude Code
- Codex
- Antigravity
- Cursor
- Kiro

把下面这句话直接发给你的 AI：

```text
帮我安装 `zach-workspace-doctor` 这个 skill，来源仓库是 `generic-skills`。直接装到全局或当前工作区，并把依赖一起检查好。
```

## 它做什么

1. **先跑确定性只读扫描脚本（不靠模型心算瞎猜）**：自动统计本机实际存在的 Agent 客户端、每次新开对话必读规则总字数、超过 60 天未更新的过期文件、各端 MCP 配置数、软链接去重后的真实 Skill 数量与超长（>180 行）文件、嵌套独立 Git 子仓，以及疑似明文密钥位置（**只报文件路径与行号，绝不回显密钥内容**）。
2. **按 8 个维度给出 100 分制体检单**：覆盖 MCP 与外部工具、规则文件阅读负担、跨 Agent 一致性与隔离、Skill 质量与脚本下沉、上下文控制、知识库与记忆、安全确认门、真实样本验收。没用到的可选模块标「未启用（不扣分）」，绝不劝你为了凑分补建新系统。
3. **给出量身减法清单并停下等确认**：把问题分成「直接砍掉/关停」「保留并加固」「按现状收敛配置」三类——单工具单目录收敛为 1 份 ≤50 行规则，多工具并行抽最小公共底线同步，绝不硬造空壳目录。
4. **获准后先备份、再瘦身、重跑校验**：所有修改前自动备份原配置文件并给出回滚路径。

## 怎么用

装好后，在你的主工作区直接对 AI 说：

```text
请用 zach-workspace-doctor 给我的电脑和当前工作区做一次只读体检，先出打分报告和减法清单，别改文件。
```

看完体检报告后，可以按你想改的力度直接回它：

- **只花 5 分钟清掉最重灾区**：
  `先帮我执行报告里的【直接砍掉/关停】项（清理鸡肋常驻 MCP 和过期规则），改之前先把原文件备份好。`
- **给单个写太长的老 Skill 去壳留核**：
  `按报告标准帮我精简 <你的 Skill 名>，砍掉教模型第一步第二步的保姆废话和过期路径，只留独有死规矩和计算脚本，先给我看对比。`
- **解决多 Agent 规则两边打架**：
  `按我现在电脑里实际装的这几个 Agent 和现有目录，帮我把公共底线收成一处维护，不要增加新目录。`

## 依赖与安全边界

- 只需要 Python 3.10+ 标准库，无需安装任何第三方依赖，无需联网。
- 第一阶段严格只读，不改写任何配置或业务文件。
- 密钥零回显：扫描报告中绝不包含任何真实 API Key / Token 字符串。

## 手动运行扫描脚本

```bash
python3 scripts/scan_workspace.py --workspace .   # 输出当前工作区与全局客户端只读盘点 JSON
python3 scripts/test_scan_workspace.py            # 运行单元测试
```

评分标尺见 `references/scoring-rubric.json`。

## 如果安装或运行出错，直接让 AI 帮你排查

把下面这段直接发给你的 AI，并把报错信息、截图或终端输出一起贴上：

```text
我已经安装了 `zach-workspace-doctor`，但现在遇到了问题。请你直接帮我排查并尽量修复：

1. 先判断是 skill 文件缺失、Python 版本问题、路径错误，还是当前 IDE 没有正确加载
2. 自动检查当前环境中和 `zach-workspace-doctor` 相关的文件与脚本权限
3. 如果可以自动修复，就直接修复
4. 修复后告诉我还需要重启 IDE、重新加载工作区，还是重新运行哪个命令
5. 最后给我一个最短的验证步骤，确认这个 skill 已经能用了
```

## 手动安装

把本目录复制到你的 skill 目录（例如 Claude Code 的 `~/.claude/skills/zach-workspace-doctor/` 或 Codex 的 `~/.codex/skills/zach-workspace-doctor/`），重新加载 IDE 即可。

仓库地址：https://github.com/zach22-1999/generic-skills

## 关于作者

关注「**Zach的进化笔记**」，获取 AI x 跨境电商的实战经验、工具和方法论：

<img src="../../assets/traffic/wechat-official-account.jpg" width="200" alt="公众号二维码" />

扫码加入交流群，一起交流 AI + 跨境电商的实战玩法：

<img src="../../assets/traffic/wechat-group.jpeg" width="200" alt="交流群二维码" />
