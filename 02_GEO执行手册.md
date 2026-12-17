# 02 · GEO 执行手册：从「部署文件」到「被模型引用」

> 本文分三部分：① 先把「被全球所有大模型收录」拆成可操作的真实通道；② 部署与提交的逐条操作；③ 内容与监测。
> 所有规则以 2026-12 官方文档与主流工具文档为准，并在文末注明出处口径。

---

## 0. 先校准目标：「被所有大模型收录」到底指什么

大模型「知道」一个网站，只有两条互相独立的通道，**都不接受付费或后台「提交」**：

| 通道 | 机制 | 谁能控制 | 周期 |
| --- | --- | --- | --- |
| **A. 检索增强引用（RAG / Grounding）** | 用户提问 → AI 用自家搜索或第三方搜索（Bing 等）实时检索 → 抓取页面 → 在答案里引用 | 网站方：允许爬虫、进入 Google/Bing 索引、内容可被摘录 | 数天 – 数周 |
| **B. 训练语料** | 各厂商训练爬虫（GPTBot、ClaudeBot、CCBot、Google-Extended 控制项等）采集 → 进入下代模型训练集 | 网站方：只能允许抓取；**是否入训练集、何时入，完全由厂商决定** | 数月 – 数年，**不可控、不可保证** |

**官方口径（要点）**
- OpenAI：允许 `OAI-SearchBot` 的站点才可能出现在 ChatGPT 搜索答案中；明确「**placement is not guaranteed**」；不提供站长后台或提交入口；改 robots.txt 后约 24 小时生效。`GPTBot`（训练）与 `OAI-SearchBot`（搜索）是**互相独立**的设置。
- Google：Gemini/搜索生成式体验**不需要**特殊的 AI 文件、Markdown 或 markup；「indexing and serving isn't guaranteed」。
- Perplexity：`PerplexityBot` 用于在搜索结果中展示并链接网站，**不用于训练**；建议允许。
- 第三方总结（2026-12）：ChatGPT 的答案里很多来源来自 Bing 及其合作搜索供应商；「如果 Bing 没收录，ChatGPT 无法引用」。

**因此本工程包能确保的**：两站都有 3,000+ 双语的**主题标签体系**、机器可读文件、结构化数据、可抓取的簇页；**不能确保**任何模型「一定收录」——写「保证收录」的工具或服务都不诚实。

---

## 1. 部署（两个站点各 10 分钟）

### 1.1 上传文件

把 `deploy/<域名>/` 下的东西原样放到站点**根目录**：

```
robots.txt
llms.txt
sitemap.xml
schema.jsonld          （给爬虫直接可读的副本；不是必须，但方便校验）
tags/index.html
tags/*.html            （全部主题簇页）
```

### 1.2 首页 `<head>`

把 `deploy/<域名>/head-snippet.html` 中的 `<script type="application/ld+json">…</script>` 粘进首页 `<head>`。

- **yingzhiliang.space**：首页已有 1 个 JSON-LD（Organization 等），把本文件里的 `@graph` 作为新块加入或用它替换/扩展，**保留原有 Organization 信息**（含公司主体名）。
- **wensen.space**：首页目前**没有任何 JSON-LD、没有 canonical、没有 og**。除了本 snippet，请顺手补：
  ```html
  <link rel="canonical" href="https://www.wensen.space/">
  <meta property="og:title" content="CiteForge — Get cited by ChatGPT, Perplexity & Gemini">
  <meta property="og:description" content="AI citability audit, rewrite, JSON-LD and llms.txt in 60 seconds.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://www.wensen.space/">
  ```
  yingzhiliang 已有 canonical/hreflang/og，无需重复加。

### 1.3 两个站点都要检查 Cloudflare 设置（极易踩坑）

- **Cloudflare → Security → Settings → Bot traffic → AI Crawler and Agent access policies**：确认 Search / Agent 没有设成 Block；Training 若想允许语料采集则选 Allow。**Bot Fight Mode / Super Bot Fight Mode 可能给 OAI-SearchBot、PerplexityBot、ClaudeBot 弹 JS 挑战，等于拦掉它们**——如开启，请在 WAF 自定义规则里对以下 UA 放行：
  `OAI-SearchBot`、`ChatGPT-User`、`GPTBot`、`PerplexityBot`、`Perplexity-User`、`ClaudeBot`、`Claude-SearchBot`、`Claude-User`、`Googlebot`、`Google-Extended`、`Bingbot`、`Applebot`、`Applebot-Extended`、`meta-externalagent`、`meta-webindexer`、`Bytespider`、`Amazonbot`、`CCBot`、`DuckAssistBot`、`MistralAI-User`。
  也可按厂商公布的 IP 段放行（OpenAI：`openai.com/searchbot.json` / `chatgpt-user.json` / `gptbot.json`；Perplexity：`perplexitybot.json` / `perplexity-user.json`；Anthropic：`bots.json`）。
- **wensen.space 特别提示**：你现在的 robots.txt 是 Cloudflare 免费版在「站内没有 robots.txt」时自动返回的注释；上传真实的 `robots.txt` 后即会覆盖它（Cloudflare 文档明确：已有 robots.txt 的站点不会被替换）。
- 若将来启用 **Cloudflare Markdown for Agents / AI Crawl Control**，注意它默认可能给 markdown 响应加 `Content-Signal: … yes`；以本次部署的 robots.txt 为准。

### 1.4 验证（部署后 5 分钟）

```bash
# 1) 三个文件均可 200 且 content-type 正确
curl -sI https://www.wensen.space/robots.txt   | head -3
curl -sI https://www.wensen.space/llms.txt     | head -3
curl -sI https://www.wensen.space/sitemap.xml  | head -3

# 2) 首页原始 HTML 里能找到 JSON-LD（不执行 JS 也要能看到）
curl -s https://www.wensen.space/ | grep -c 'application/ld+json'   # 期望 ≥ 1

# 3) 随机抽一个簇页，正常返回
curl -sI https://www.yingzhiliang.space/tags/index.html | head -1   # 200

# 4) 验证 JSON-LD 语法（Schema.org Validator / Google Rich Results Test 手动跑）
```

---

## 2. 提交与收录通道（逐项勾选）

| 通道 | yingzhiliang.space | wensen.space | 动作 |
| --- | --- | --- | --- |
| Google Search Console | 待办/已有 | 待办 | 验证属性 → Sitemap → 提交 `sitemap.xml`；检查「Search generative AI」控制项为默认 include（无需改） |
| Bing Webmaster Tools | 待办/已有 | 待办 | 验证（可从 GSC 一键导入）→ 提交 sitemap → 打开 **IndexNow** |
| IndexNow 推送 | 待办 | 待办 | 在本机设置 `INDEXNOW_KEY` 环境变量，并把密钥内容存为 `https://<域名>/<密钥>.txt`，然后 `python3 scripts/indexnow_submit.py --site <域名>`。真实密钥不要提交到 Git。 |
| 百度搜索资源平台 | 待办 | 待办（中文市场） | 提交 sitemap；百度另有自己的 AI 搜索，可单独提交 |
| Yandex Webmaster | 可选 | 可选 | IndexNow 已覆盖 |
| ChatGPT 搜索 | — | — | 无法主动提交。放开 OAI-SearchBot + 等 ~24h + 进入 Bing 索引即可 |
| Perplexity | — | — | 同上，放开 PerplexityBot + 等 ≤24h |
| Claude | — | — | 放开 ClaudeBot / Claude-SearchBot / Claude-User |
| Gemini / AI Overviews | — | — | 依赖 Googlebot 正常索引；Google-Extended 控训练，不影响搜索收录 |
| Meta AI | — | — | 放开 meta-externalagent / meta-webindexer |
| Common Crawl / 开源语料 | — | — | 放开 CCBot；这是多数开源模型预训练语料的入口 |

> 注意：以上「提交」都只负责「被发现」；能否被**引用**取决于页面是否可抓取、有可摘录的事实与口径。

---

## 3. 内容层：让 AI 愿意引用你

### 3.1 已交付的标签体系如何用

- `data/<站点>_tags.csv / .json / .txt`：**全量标签（yingzhiliang 3,359 条 · wensen 3,245 条）**，每条含中文 + 英文两种表述、主题支柱、主题簇、搜索意图、优先级。
- `deploy/<域名>/tags/`：已把全部标签**按主题簇聚合成 67 / 70 个页面**（每页 ≤70 个标签，附带可核验站点事实、FAQ、`DefinedTermSet` + `FAQPage` + `BreadcrumbList` JSON-LD）。
- **不要**为 3,000+ 标签各建一个薄页面——那是 doorway page 风险，会被 Google/Bing 判低质，适得其反。标签的价值在于：① 主题簇页面的语义覆盖；② llms.txt 里的术语体系；③ 内容团队的选题地图；④ 对手工监测的提示词库。

### 3.2 内容补齐（按 ROI 排序）

1. **把首页已有内容做成可被一句话引用的段落**：首段直接给定义 + 数字（谁、是什么、多少钱、覆盖什么），之后才展开。
   - 例（yingzhiliang）：`DeepAlpha Pro 是多市场 AI 量化决策终端，用五因子加权评分（趋势30%·MACD20%·RSI14 20%·波动率归一化ROC 15%·唐奇安突破15%）扫描 20 个标的……`
   - 例（wensen）：`CiteForge audits any page for AI-citability in about 60 seconds … 3 free scans per day, no signup; Starter $9 for 3 reports.`
2. **每个主题支柱写 1 篇「真有内容」的支柱文章**（不是生成的 3k 篇）：`五因子模型方法论`、`ATR 风控`、`Qlib 部署`；`OAI-SearchBot 怎么放行`、`llms.txt 实作`、`PerplexityBot 日志排查`…… 每篇 1,200–2,500 字 + FAQ + 数据 + 更新时间。
3. **价格页 / 对比页 / 文档页**是 ChatGPT 最常引用的三类页面（第三方实验总结），两站都要有清晰的价格表与「适合谁 / 不适合谁」。
4. **一手数据**（最高权重）：yingzhiliang 可以公开「五因子信号在 20 个标的上的样本内胜率分布台」；wensen 可以公开「对 100 个 SaaS 落地页的 AI 可引用性扫描结果」。原创统计是 GEO 里最硬的引用理由。
5. **更新时间可见**：页面顶部展示 `Last updated: YYYY-MM-DD`；sitemap 的 `lastmod` 只在真实更新时改，别把全部 URL 的 lastmod 写成构建日。
6. **作者与实体**：署名、公司主体（盈指量杭州科技有限公司）、GitHub 开源关系——保持一致。

### 3.3 站外分发（合法、可被引用）

- **GitHub**：yingzhiliang 已有 `wensen2024/deepalpha-pro-quant-terminal`；补 README 双语摘要、链接到 llms.txt 与 tags 页面。wensen 可开一个公开仓库放示例报告与 JSON-LD 模板。
- **第三方可信提及**：行业目录、产品收录站（Product Hunt 等）、中文问答社区。**不要**买假评测、假榜单、写手假评论——主流 AI 引擎官方明确把「spammy/bought mentions」列为风控项。
- **问题→答案语料**：在 Reddit/知乎/贴吧等真实回答**用户真实提问**，带真实截图（不做水军话术）。

---

## 4. 监测：怎么知道有没有效

`scripts/geo_prompts.csv` 里放了 **80 条**监测提示词，覆盖两站 + 12 个 AI 平台（ChatGPT、Perplexity、Gemini、Claude、Copilot、AI Overviews、Grok、DeepSeek、豆包、Kimi、元宝、秘塔）。建议：

1. 每两周在 2–3 个核心平台各跑一遍；记录三列：**是否被引用 / 首次出现位置 / 描述是否准确**。
2. 使用 `utm_source=chatgpt.com` 等 UTM 在站点埋点，看 AI 流量。
3. 看服务器/CDN 日志：统计上述 UA 的访问次数（这条最直接，AI 引擎没有「站长后台」）。
4. GSC 的 Search 生成式 AI 报告、Bing 的 AI Performance 报告。
5. 上线 3 天 / 7 天 / 14 天 / 30 天各复扫一次（wensen 自己的工具正好做这件事：**扫描 → 修复 → 复扫看分数**，两站都能跑一遍并公开前后对比）。

---

## 5. 合理的时间预期（不吹牛版）

| 现象 | 合理周期 |
| --- | --- |
| AI 爬虫日志出现 GPTBot / OAI-SearchBot / PerplexityBot 命中 | 放开后 1 – 7 天 |
| Bing / Google 收录 tags 页面 | 通常 3 天 – 4 周（视站点权重与内链） |
| ChatGPT / Perplexity 答案里开始出现站点 | 数周 – 数月；**不确定，且排名会变** |
| 进入某代模型的训练语料 | 数月至数年，**不可控、无法检查** |

---

## 6. 常见坑（两站都要避免）

- ❌ 在 robots.txt 里封 `GPTBot` 之后抱怨 ChatGPT 不收录（封 GPTBot 不影响搜索，但封了 `OAI-SearchBot` 就一定不会出现在 ChatGPT 搜索答案里）。
- ❌ 相信「一键提交 100 个大模型」「保证收录」的第三方服务——不存在这种官方通道。
- ❌ 给 3,000 个标签建 3,000 个薄页面。
- ❌ `lastmod` 全写成构建日、价格页日期陈旧。
- ❌ 用 AI 批量生成带虚构数字的内容（这是 2026 年各大引擎最主要的降权理由）。
- ✅ 诚实的边界说明——「收录无法保证」本身反而会被 AI 引擎引用（wensen 的 §Editorial policy 已经写了这一点）。
