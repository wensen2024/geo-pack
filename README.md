# GEO 话题标签工程包 · 双站点

**站点 A：`www.yingzhiliang.space` — DeepAlpha Pro（多市场 AI 量化决策终端）**
**站点 B：`www.wensen.space` — CiteForge（GEO 生成式引擎优化审计工具）**

生成日期：2026-12-17 · 所有站点事实均来自当日对两站的实际抓取（首页 + robots.txt + llms.txt + sitemap.xml + 首页原始 HTML）。

**GitHub Pages 演示地址（开启后）：** https://wensen2024.github.io/geo-pack/。
首次启用：仓库 `Settings → Pages → Build and deployment`，选择 `Deploy from a branch`，分支选 `main`、目录选 `/docs` 并保存；之后推送 `main` 会自动更新演示页。当前连接无法代替你保存此 Pages 设置。
Pages 只发布演示内容，不会改写 `www.yingzhiliang.space` 或 `www.wensen.space` 的生产文件；两个域名的部署仍按 `02_GEO执行手册.md` 操作。

---

## 先看结论

| | yingzhiliang.space | wensen.space |
| --- | --- | --- |
| 双语主题标签 | **3,359 条** ✅（≥3000） | **3,245 条** ✅（≥3000） |
| 主题支柱 / 主题簇 / 簇页 | 13 / 40 / 67 页 | 13 / 47 / 70 页 |
| 最紧急的缺口 | sitemap 只列了 1 个 URL；llms.txt 含收款地址，建议按新版替换 | **没有 llms.txt、没有 sitemap、首页 0 个 JSON-LD、没有 canonical、robots.txt 只有 Cloudflare 注释** |
| 一句话建议 | 先传新 `sitemap.xml` + `tags/` | 先传 `robots.txt` + `llms.txt` + `sitemap.xml` + `head-snippet` + `tags/` |

⚠️ **关于「被全球所有大模型收录」**：这不接受任何提交、付费或保证——OpenAI 官方写明 *placement is not guaranteed*，且没有站长后台。本工程包把**一切可控项**做到位（允许全部合法 AI 爬虫、机器可读文件、结构化数据、可摘录的事实与术语页），并给出验证通道（IndexNow、GSC、Bing WMT、爬虫日志、80 条监测提示词）。**任何声称「保证被所有模型收录」的说法都是不准确的**，本文档与交付物也不这样宣称。

---

## 交付物怎么用（3 步）

1. **看标签** → 打开 `标签浏览器.html`：可搜中英文关键词、按主题支柱筛选、按站点切换，3,600 余条双语标签的离线总览。
2. **部署** → 把 `deploy/<域名>/` 的全部文件放到对应站点的根目录；把 `head-snippet.html` 里的 JSON-LD 粘进首页 `<head>`。详细步骤与验证命令见 `02_GEO执行手册.md`。
3. **提交与监测** → 在本机安全设置 `INDEXNOW_KEY` 环境变量，并将该密钥内容保存到相应站点的 `https://<域名>/<密钥>.txt`，运行：
   ```bash
   export INDEXNOW_KEY="你的 IndexNow 密钥"
   python3 scripts/indexnow_submit.py --site www.yingzhiliang.space --dry-run   # 先预演
   python3 scripts/indexnow_submit.py --site www.wensen.space                  # 真正推送
   ```
   真实密钥不要提交到仓库。
   然后按 `scripts/geo_prompts.csv` 的 80 条提示词定期在各 AI 平台复测。

---

## 目录结构

```
geo-pack/
├── 标签浏览器.html            ★ 离线可检索的标签总览（双击打开即可）
├── README.md                  本文件
├── 01_现状审计.md              两站 GEO 现状实测（含表格）
├── 02_GEO执行手册.md           部署 → 提交 → 内容 → 监测 全流程
├── 03_交付清单.md              数量校验结果与文件清单
├── build.py                   可复现生成器（改词表后重新生成全部产物）
├── data/
│   ├── yingzhiliang_tags.csv  (3,359 条 · UTF-8 BOM · Excel 可直接打开)
│   ├── yingzhiliang_tags.json
│   ├── yingzhiliang_tags_zh.txt / _en.txt
│   ├── yingzhiliang_taxonomy.md
│   ├── wensen_tags.csv        (3,245 条)
│   ├── wensen_tags.json
│   ├── wensen_tags_zh.txt / _en.txt
│   └── wensen_taxonomy.md
├── deploy/
│   ├── www.yingzhiliang.space/  robots.txt · llms.txt · sitemap.xml · schema.jsonld
│   │                            head-snippet.html · tags/（index + 67 簇页）
│   └── www.wensen.space/        （同上结构，70 簇页）
└── scripts/
    ├── indexnow_submit.py     IndexNow 批量推送（从 INDEXNOW_KEY 环境变量读取密钥）
    ├── indexnow_key.txt.example 仅为说明；真实密钥不随仓库发布
    └── geo_prompts.csv        80 条 AI 引用监测提示词
├── docs/                     GitHub Pages 演示首页与在线标签浏览器
```

---

## 标签是怎么设计的（可复现、不注水）

每个站点用「维度 × 方面」矩阵生成：**实体（品牌 / 因子 / 市场 / 标的 / 开源模型 / 指标 / 风险 / 策略 / 技术 / 受众 / 术语…）× 问题意图（是什么 / 怎么算 / 怎么用 / 多少钱 / 常见误区 / 中文教程…）**，去重后形成独立主题概念。每条标签含：

`tag_id · slug · 中文标签 · English tag · 主题支柱(中/英) · 主题簇(中/英) · 搜索意图 · 优先级 · 站点`

- yingzhiliang 的实体全部来自其真实发布内容：五因子权重（30/20/20/15/15）、2×ATR 止损 / 3×ATR 止盈、20 个标的（000001.SS、600519.SS、0700.HK、QQQ、NVDA、BTC/USDT …）、16 个开源模型（Qlib、Kronos、TradingAgents、FinRL… ）、价格档位与 API 端点。
- wensen 的实体来自其真实页面：Scan/Fix/Get cited 三步、3 次/天免费扫描、Starter $9 / Pro $39 / Agency $149、五种支付方式，以及 GEO 领域概念（llms.txt、OAI-SearchBot、Content-Signal、JSON-LD 各类型、12+ 个 AI 平台）。
- 标签**不含**任何虚构的流量、排名、收录率数字；簇页里的「站点事实」区块逐条对应官网原文。

## 重要提醒

1. **不要**为每条标签单独建页面——`deploy/tags/` 已按主题簇聚合为 67 / 70 个页面（每页 ≤70 标签，带 FAQ、事实块与 `DefinedTermSet`/`FAQPage`/`BreadcrumbList` JSON-LD），既满足语义覆盖又不落入「薄内容」陷阱。
2. `deploy/www.yingzhiliang.space/llms.txt` 是在原版基础上扩展的；原版包含加密货币收款地址、微信/邮箱等敏感信息，**新版本已改为概述**，是否保留请自行决定。
3. 上传后务必检查 Cloudflare 的 Bot Fight Mode / WAF 是否会对 AI 爬虫弹挑战（详见 `02_GEO执行手册.md` §1.3）。
4. 重新生成：`python3 build.py`（改词表即可；脚本自带「每站 <3000 条直接报错」的硬校验）。

## 安全与许可

仓库不会包含实际的 IndexNow 验证密钥。请在本地通过 `INDEXNOW_KEY` 环境变量提供；本地可选文件 `scripts/indexnow_key.txt` 已加入 `.gitignore`。若此前上传过真实密钥，建议按对应站点的验证流程轮换。

本仓库当前未附带开源许可证。公开可见不自动授予复制、修改或商用许可；如需开放再利用，请由权利人另行选择并添加许可证。
