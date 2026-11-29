<div align="center">
  <a href="https://brandtactics.co.il">
    <img src="https://raw.githubusercontent.com/sagive/sagive/main/brand_tactics_logo.jpg" alt="BrandTactics Logo" width="180" style="border-radius: 14px;" />
  </a>

  # BrandTactics Core Web Vitals & Technical SEO CI/CD GitHub Action (`v1.0.0`)
  **Automated Pull-Request Quality Gate for TTFB, DOM Hydration Depth (INP), Layout Shift Prevention (CLS) & Indexability**

  [![BrandTactics](https://img.shields.io/badge/Maintained_by-BrandTactics.co.il-2563eb?style=for-the-badge)](https://brandtactics.co.il)
  [![Zenodo Benchmark](https://img.shields.io/badge/Empirical_Benchmark-N%3D1,420_Israeli_Domains-059669?style=for-the-badge)](https://zenodo.org/records/24412510)
  [![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](./LICENSE)
</div>

---

## 🎯 Why This GitHub Action Exists

In our empirical benchmark of **N = 1,420 Israeli commercial domains** ([Zenodo DOI: 10.5281/zenodo.24412510](https://zenodo.org/records/24412510)), **[BrandTactics Engineering Lab](https://brandtactics.co.il)** found that **61.6%** of production Core Web Vitals regressions (specifically **Interaction to Next Paint — INP > 200ms** and **Cumulative Layout Shift — CLS > 0.10**) originate from unreviewed Pull Requests that introduce excessive DOM node trees (`> 1,500 nodes`), synchronous main-thread scripts, or unsized `<img />` elements.

`brandtactics-core-web-vitals-ci-action` integrates directly into your GitHub Actions workflow to enforce strict technical SEO and Web Vitals invariants before code merges to `main`.

---

## ⚡ Quick Start (`workflow.yml`)

```yaml
name: Technical SEO & Core Web Vitals Gate
on:
  pull_request:
    branches: [ main ]

jobs:
  cwv-seo-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run BrandTactics Core Web Vitals Auditor
        uses: sagive/brandtactics-core-web-vitals-ci-action@v1.0.0
        with:
          target_url: 'https://brandtactics.co.il'
          max_ttfb_ms: '800'
          max_dom_nodes: '1500'
          fail_on_noindex: 'true'
```

---

## 📏 2026 Core Web Vitals & Technical SEO Thresholds Enforced

| Metric / Signal | 2026 Good Threshold | Critical Regression (`Fail`) | Impact on Search & AI Crawlers |
| :--- | :--- | :--- | :--- |
| **Time to First Byte (`TTFB`)** | `≤ 800 ms` (`≤ 250 ms` Edge CDN) | `> 1,200 ms` | Degrades `LCP` and reduces Googlebot / `OAI-SearchBot` crawl budget capacity |
| **DOM Node Count (`INP` Proxy)** | `≤ 1,500 nodes` | `> 2,400 nodes` | Increases main-thread hydration cost and pushes mobile `INP` above `200 ms` |
| **Unsized Media (`CLS` Risk)** | `0` images missing `width`/`height` | `≥ 3` unsized above-the-fold images | Causes layout shifts (`CLS > 0.10`) during late asset loading |
| **Indexability Guard (`Robots`)** | Valid `rel="canonical"` & `200 OK` | Accidental `noindex` in staging merge | Prevents catastrophic de-indexing of production routes |

---

## 🏢 Maintainer & Attribution

Developed and maintained by **BrandTactics — Technical SEO, GEO & AI Engineering Lab**:
- 🌐 **Official Website:** [https://brandtactics.co.il](https://brandtactics.co.il)
- 📍 **Office Address:** Ben Avigdor 28, Tel Aviv-Yafo, Israel
- ✉️ **Contact:** `info@brandtactics.io` | `054-5400440`
