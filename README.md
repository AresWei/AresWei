<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="AresWei, AI product manager: I turn generative AI into products people pay for. 60+ AI models shipped, 10K+ daily active users on the platform, four years in AI product, PRs merged into open-source projects." src="assets/banner-light.svg" width="100%">
</picture>

I'm AresWei. I've worked in AI product for four years, shipping consumer AIGC products and building agents for enterprises on-site. I came to AI from four years in architecture and interior design, and I still think about products the way I thought about buildings: who walks in, where they get stuck, and what has to hold up under load.

I write code too. Mostly that means prototypes, and fixes to the open-source tools I use every day.

You can reach me at [areskennard@gmail.com](mailto:areskennard@gmail.com).

<sub>中文：AI 产品经理，做消费级 AIGC 和企业级 Agent；此前四年建筑与室内设计。也写代码，给日常在用的开源工具修 bug。</sub>

### Selected work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/case-textile-dark.svg">
  <img alt="TC68 Textile Agent: an end-to-end AI platform for textile design, built on-site at a textile company. I led the AI design and production modules. Two years embedded, design cycle over 50% faster, 100+ people trained, core project manager." src="assets/case-textile-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/case-kiosk-dark.svg">
  <img alt="Magic Mirror AI photo kiosk: I owned the experience and template system. 400+ templates, 30 seconds from photo to result, 5,000+ uses a day, 32.4% scan-to-pay on AI video templates, 21.6% repeat shoots." src="assets/case-kiosk-light.svg" width="100%">
</picture>

### On the side

- **[Crawl_for_agent](https://github.com/AresWei/Crawl_for_agent)**: collection and research toolkit for agents. It pulls in web and platform sources and answers with citations, through MCP or Grok X Search.
- **[cogbias-lab](https://github.com/AresWei/cogbias-lab)**: a multi-agent setup for studying how cognitive biases interact inside LLMs.
- **[ComfyUI workflows](https://github.com/AresWei/ComfyUi-Ares-Workflows)**: workflows I use in production AIGC work.

### Open source

I fix bugs I run into, then fix the whole class of bug so it doesn't come back in a slightly different form.

<details>
<summary><b>Merged upstream</b>: AWS CDK, jsii, highlight.js, cryptography, Pillow, bat and more</summary>
<br>

| Project | Merged | A recent one |
|---|---|---|
| [cdklabs/cdk-from-cfn](https://github.com/cdklabs/cdk-from-cfn/pulls?q=is%3Apr+author%3AAresWei+is%3Amerged) | 15 | Generated Go, Java and TypeScript now escape template strings correctly |
| [aws/jsii-compiler](https://github.com/aws/jsii-compiler/pulls?q=is%3Apr+author%3AAresWei+is%3Amerged) | 7 | Warn when enum members share a value (JSII1013) |
| [aws/aws-cdk-cli](https://github.com/aws/aws-cdk-cli/pull/2233) | 3 | Hosted zone lookup no longer breaks on domain names with uppercase letters |
| [highlightjs/highlight.js](https://github.com/highlightjs/highlight.js/pull/4693) | 3 | Lua long brackets close only at the same level |
| [pyca/cryptography](https://github.com/pyca/cryptography/pull/16154) | 2 | A clearer error when an RFC 4514 string fails to parse |
| [python-pillow/Pillow](https://github.com/python-pillow/Pillow/pull/10733) | 1 | Carriage returns are escaped when writing PDF strings |
| [sharkdp/bat](https://github.com/sharkdp/bat/pull/4190) | 1 | `--help` uses 24-bit color only on truecolor terminals |

[See every merged PR →](https://github.com/search?q=is%3Apr+author%3AAresWei+is%3Amerged+-user%3AAresWei&type=pullrequests)
</details>

<sub>The sheets are drawn by [`scripts/gen.py`](scripts/gen.py). A weekly Action keeps the PR count on the first sheet current; the table is a snapshot from December 2026.</sub>
