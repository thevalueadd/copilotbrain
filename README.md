# Copilot Architectural Brain

A community source-of-truth map of Microsoft AI: Copilot first, plus Foundry.

It shows how everything connects, how each part is licensed, and links every node to official Microsoft documentation.

> **An independent community project, not affiliated with or endorsed by Microsoft.**
> Licensing and features change often. Always check Microsoft's official documentation before you plan or buy.

## What's in the brain

- **139 nodes and 247 links.** They cover the Copilot app, Copilot in Microsoft 365 apps, Copilot Studio and Power Platform, data sources and Microsoft IQ, model choice, Foundry, admin and security (including Agent 365), and hybrid intelligence.
- **Licence tags on every node:**
  - Microsoft 365 Copilot licence
  - Copilot Chat (basic)
  - Copilot credits
  - Azure consumption
  - Included with Microsoft 365 (Agent 365 core)
  - Separate licence
- **Status tags:** Frontier, private preview, US only, Copilot+ PC required and Microsoft IQ.
- **Integration types:** connectors, MCP, APIs, agent to agent, extensions and outbound.
- **Model hosting levels:** hosted by Microsoft, Microsoft subprocessor, or independent processor, and how Foundry differs.
- **Official links:** Microsoft Learn first, then Microsoft blogs and support pages.

## What's here

| Folder | What it holds |
|---|---|
| [`brain/`](brain/) | **The brain:** `Microsoft_Copilot_Architecture_Map.md`, an Obsidian-style notes file with wikilinks and tags. **This is the master source**: everything else is built from it. |
| [`data/`](data/) | `links.json` (official links per node) and `Copilot_Brain_Licence_Matrix.xlsx` (every node with its licences, status, integration type and links, plus summary counts). |
| [`map/`](map/) | `index.html`, the interactive "JARVIS" map, with five designs, sphere and flat views, a licence view and an integration view. Open it in a browser. It loads D3 from cdnjs. |
| [`posters/a1-v2/`](posters/a1-v2/) | The A1 architecture poster, version 2.0 (PDF, SVG, preview and the script that builds it). |
| [`posters/cheese-wheel/`](posters/cheese-wheel/) | The A1 "cheese wheel" poster, version 1.0 (PDF, SVG, preview and the script that builds it). |
| [`prompts/`](prompts/) | A starter prompt for building your own poster from the brain, for the model bake-off. |

### The posters are behind the brain

The brain has moved on since both posters were built:
- version 2.0 still has DeepSeek and Reasoning Models;
- neither poster has the newer Foundry, FinOps and Agent 365 nodes, the Agent 365 core licence tag or the model hosting levels.

Their build scripts predate the Agent 365 core tag, so they need a small update before they can be rebuilt. Treat the PDFs as a snapshot.

## Using it

- **Obsidian:** drop `brain/Microsoft_Copilot_Architecture_Map.md` into a vault. Wikilinks and tags such as `#licence/copilot-credits` and `#integration/mcp` work straight away.
- **The map:** open `map/index.html` locally, or publish the `map/` folder with GitHub Pages.
- **The spreadsheet:** open `data/Copilot_Brain_Licence_Matrix.xlsx` and filter the Nodes table by any column.

## Contributing

Corrections and additions are welcome. Open an issue with the **Correction or addition** template. It asks for:
- the node;
- the change;
- a link to an official Microsoft source.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules the brain follows, such as not naming specific premium models.

## Versioning

- **1.1, 1.2 and so on:** small additions and fixes.
- **2.0:** a big Microsoft change, such as a new licence model.

Every poster carries its version, date and the model that built it. See [CHANGELOG.md](CHANGELOG.md); the brain also keeps a detailed changelog at its end.

## Licence

The brain, data, map and posters are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE).

When you use or build on them, credit:

> Built from the Copilot Architectural Brain by Alex

Microsoft logos and product names are trademarks of Microsoft and are **not** covered by this licence. The logos in `map/logos/` are included for non-commercial community use only. The Copilot Architectural Brain logo is also outside the CC licence.

This is a starting point, not legal advice.
