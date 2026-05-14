# zach-md-html

> **作者**：Zach ｜ 公众号「Zach的进化笔记」
>
> Learn in public！把 markdown 当源文件，把 HTML / DOCX 当可交付产物。

---

## 这个 Skill 做什么

`zach-md-html` 是一个面向 AI IDE 的文档转换与发布流水线。它把常见的文档工作拆成四个稳定能力：

| 你要做什么 | 能力 | 入口脚本 |
|---|---|---|
| PDF / DOCX / PPTX / XLSX / URL / 图片 / 音频转 markdown | 万物转 md | `scripts/any_to_md.py` |
| markdown 转成漂亮、可打开即用的 HTML | md 转 HTML | `scripts/md_to_html.py` |
| HTML / 网页正文转回 markdown | HTML 转 md | `scripts/html_to_md.py` |
| markdown 转成适合投稿、审校、交付的 DOCX | md 转 DOCX | `scripts/md_to_docx.py` |

核心原则很简单：**md 是源代码，HTML / DOCX 是产物**。写作、修改、版本管理都留在 md；分发、展示、审校才输出成 HTML 或 DOCX。

## 三档 HTML 模式

`md_to_html.py` 默认走稳定的 Pandoc + CSS 主题路径，同时为 AI 生成更复杂工作面保留明确规则。

| 模式 | 适合场景 | 产出方式 |
|---|---|---|
| `default` | 文章、报告、教程、长文 | Pandoc + 主题 CSS |
| `workspace` | 方案对比、计划看板、事故复盘、周报、解释器 | AI 按参考文档生成工作面 HTML |
| `free-design` | 高定制页面、交互原型、特殊视觉表达 | AI 自由设计单文件 HTML |

内置阅读主题：

- `article`：Tufte / 编辑部风，适合深度文章
- `report`：白皮书风，适合报告和表格密集内容
- `reading`：极简阅读风，适合纯文字发布
- `interactive`：长文档导航风，适合章节、教程、手册
- `wechat`：公众号粘贴预览，适合把文章转成可复制的富文本

## 推荐安装方式：让 AI 帮你装

推荐在 Claude Code、Codex、Cursor 这类 IDE 里直接用自然语言安装。

把下面这句话发给你的 AI：

```text
帮我安装 `zach-md-html` 这个 skill，来源仓库是 `https://github.com/zach22-1999/generic-skills` 的 `skills/zach-md-html` 目录。直接装到当前工作区，并检查 pandoc 和 Python 依赖是否可用。
```

手动安装仍然保留，但只作为降级方案：
[../../docs/manual-install.md](../../docs/manual-install.md)

## 使用方法

### 让 AI 直接调用

安装后可以直接说：

```text
把这个 PDF 转成 markdown
把这篇 md 做成 article 风格 HTML
把这个网页正文存成 md
把这些章节 md 合成一份出版社审校用 docx
对比这三个方案，做成一个工作面 HTML
```

### 手动运行脚本

```bash
# PDF / DOCX / PPTX / XLSX / URL -> md
python3 scripts/any_to_md.py input.pdf -o output.md

# md -> HTML
python3 scripts/md_to_html.py output.md --theme article -o article.html
python3 scripts/md_to_html.py output.md --theme report -o report.html
python3 scripts/md_to_html.py output.md --theme interactive -o interactive.html

# HTML / URL -> md
python3 scripts/html_to_md.py "https://example.com/article" -o article.md

# md -> DOCX
python3 scripts/md_to_docx.py article.md --page-size a4 -o article.docx
```

示例文件见：

- [examples/input/md-vs-html.md](./examples/input/md-vs-html.md)
- [examples/workspace/comparison/input.md](./examples/workspace/comparison/input.md)
- [examples/workspace/comparison/output.html](./examples/workspace/comparison/output.html)

## 依赖

| 依赖 | 用途 | 安装 |
|---|---|---|
| `pandoc` | md 转 HTML | `brew install pandoc` / `apt install pandoc` |
| `markitdown` | 万物转 md | `python3 -m pip install 'markitdown[all]'` |
| `html-to-markdown` | HTML 转 md | `python3 -m pip install html-to-markdown` |
| `trafilatura` | URL 正文提取 | `python3 -m pip install trafilatura` |
| `python-docx` + `Pillow` | md 转 DOCX | `python3 -m pip install python-docx Pillow` |

也可以一次安装：

```bash
python3 -m pip install -r requirements.txt
```

`pandoc` 是系统二进制，不包含在 `requirements.txt` 里，需要单独安装。

## 如果安装或运行出错，直接让 AI 帮你排查

把下面这段发给你的 AI，并附上报错信息：

```text
我已经安装了 `zach-md-html`，但现在遇到了问题。请你直接帮我排查并尽量修复：

1. 先检查 `SKILL.md`、`scripts/`、`templates/`、`references/` 是否完整
2. 检查 pandoc 是否安装：`pandoc --version`
3. 检查 Python 依赖是否安装：`python3 -m pip install -r requirements.txt`
4. 用 `examples/input/md-vs-html.md` 跑一次 `scripts/md_to_html.py`
5. 如果可以自动修复，就直接修复；最后给我一个最短验证步骤
```

## 目录结构

```text
zach-md-html/
├── SKILL.md
├── README.md
├── NOTICE.md
├── requirements.txt
├── scripts/
│   ├── any_to_md.py
│   ├── html_to_md.py
│   ├── md_to_docx.py
│   └── md_to_html.py
├── templates/
│   ├── article/
│   ├── interactive/
│   ├── reading/
│   ├── report/
│   └── wechat/
├── references/
└── examples/
```

## Attribution

这个公开版基于 MIT 授权的 `huashu-md-html` 思路和脚本继续整理，并加入 Zach 的公开仓库安装文案、三档 HTML 工作面说明、发布审计和通用示例。原始 MIT 授权说明见 [LICENSE](./LICENSE)，补充说明见 [NOTICE.md](./NOTICE.md)。

## 关于作者

关注「**Zach的进化笔记**」，获取 AI x 跨境电商的实战经验、工具和方法论：

<img src="../../assets/traffic/wechat-official-account.jpg" width="200" alt="公众号二维码" />

扫码加入交流群，一起交流 AI + 跨境电商的实战玩法：

<img src="../../assets/traffic/wechat-group.jpeg" width="200" alt="交流群二维码" />

## License

MIT
