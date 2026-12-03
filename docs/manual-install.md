# Manual Install

当你的 IDE 暂时不能一步完成“自然语言安装”时，再使用这份手动安装说明。

## 1. 克隆仓库

```bash
git clone https://github.com/zach22-1999/generic-skills.git
cd generic-skills
```

## 2. 找到目标 skill

当前示例：

- `skills/zach-leadership-coach`
- `skills/zach-term-miner`
- `skills/zach-workspace-doctor`

> `skills/zach-md-html` 已降级为兼容备用，不建议新安装。只有需要保留现成 Markdown 结构并机械转换旧主题 HTML 时才使用。

## 3. 放到你的工作区

### Claude Code / Claude App

把目标 skill 目录复制到你的工作区：

```bash
mkdir -p /path/to/your-workspace/.claude/skills
cp -R skills/zach-leadership-coach /path/to/your-workspace/.claude/skills/
cp -R skills/zach-term-miner /path/to/your-workspace/.claude/skills/
```

### Codex / Cursor

优先还是让 AI 读取仓库中的 skill 并帮你完成安装。  
如果你必须手动处理，请把目标 skill 目录复制到你自己的工作区技能目录，或按你当前 IDE 的本地 skill/import 机制指向该目录。

## 4. 验证

安装完成后，对 AI 说：

```text
请使用 zach-leadership-coach，帮我做一次领导力原则自检。
```

兼容转换器如已安装，可用“请显式使用 zach-md-html，不要重组内容，只把现成 Markdown 机械转换成 HTML”验证；普通 HTML 报告不应安装或调用它。
