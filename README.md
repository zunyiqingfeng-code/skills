# Agent Skills For Real Engineers

My Claude Code agent skills for engineering automation, CAD control, simulation, academic writing, and more.

## CAD & Engineering

- **cad-mcp** — Control 2D CAD software (AutoCAD, GstarCAD, ZWCAD) via Python COM interface with natural language commands.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/cad-mcp
  ```
- **solidworks-automation** — SolidWorks CAD automation via Python COM. Part modeling, assemblies, drawings, sheet metal, weldments, simulation, export. SW2020-2025.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/solidworks-automation
  ```

## Simulation & Modeling

- **simulink-builder** — Programmatic Simulink model builder for power electronics via MATLAB MCP. Simscape Electrical (powerlib) models with auto error correction.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/simulink-builder
  ```
- **matlab-automation** — Automate MATLAB operations via COM and MCP interfaces. Script execution, code evaluation, Simulink modeling, figure generation.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/matlab-automation
  ```

## Academic & Writing

- **thesis-workflow-agent** — Academic thesis automation via Word COM. Template generation, format normalization, quality checking, document analysis.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/thesis-workflow-agent
  ```
- **cnki-learning-framework** — Academic research framework for CNKI. Paper reading guidance, literature management, research methodology.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/cnki-learning-framework
  ```

## Design & Prototyping

- **huashu-design** — High-fidelity HTML prototyping, interactive demos, slide decks, animations with expert review and design exploration.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/huashu-design
  ```
- **web-design-engineer** — Build visual Web artifacts: pages, dashboards, prototypes, slide decks, animations, data visualizations.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/web-design-engineer
  ```

## Data & Media

- **media-crawler-platform** — Media crawling platform for Bilibili, Xiaohongshu, Pexels with proxy support and anti-detection.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/media-crawler-platform
  ```
- **markitdown-converter** — Convert documents (PDF, Word, Excel, PPT, images, audio) to Markdown using Microsoft MarkItDown.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/markitdown-converter
  ```
- **vision-analyzer** — Analyze image content with multi-language output and comprehensive type detection.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/vision-analyzer
  ```

## Browser & Automation

- **browserwing** — Browser automation controlling Chrome for navigation, clicking, input, screenshots, data extraction.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/browserwing
  ```
- **smart-clear** — Intelligent context clearing with auto-restore via SessionStart hook.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/smart-clear
  ```

## Utilities

- **file-organizer** — Automatically organize desktop files by type into categorized folders.
  ```
  npx skills@latest add zunyiqingfeng-code/skills/file-organizer
  ```

## Skill Structure

Each skill follows the [Matt Pocock skills pattern](https://github.com/mattpocock/skills):

```
skill-name/
├── SKILL.md           # Main instructions (required)
├── REFERENCE.md       # Detailed docs (optional)
├── scripts/           # Utility scripts (optional)
└── examples/          # Usage examples (optional)
```

SKILL.md frontmatter format:

```yaml
---
name: skill-name
description: What it does. Use when [specific triggers].
---
```

## Adding a New Skill

Install the `skills` CLI and add any skill:

```bash
npx skills@latest add zunyiqingfeng-code/skills/<skill-name>
```

## License

MIT
