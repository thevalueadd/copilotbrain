# Copilot Architectural Brain

A community source-of-truth map of Microsoft AI: Copilot first, plus Foundry.

The brain describes:
- how everything connects;
- how each part is licensed;
- the official Microsoft documentation for every part.

The repository has two parts:

- **The brain:** one plain Markdown file you can read, search, drop into Obsidian, or build your own diagrams, posters, spreadsheets and tools from.
- **Copilot Brain:** an interactive map that shows the brain as a 3D sphere of connected nodes, so you can explore it, filter it by integration type, and click any node for its notes and official links.

**[Open the live Copilot Brain map](https://thevalueadd.github.io/copilotbrain/copilot-brain/)**

![Copilot Brain, the interactive map of the brain](images/copilot-brain-map.png)

> **An independent community project, not affiliated with or endorsed by Microsoft.**
> Licensing and features change often. Always check Microsoft's official documentation before you plan or buy.

## The brain

[`brain/Microsoft_Copilot_Architecture_Map.md`](brain/Microsoft_Copilot_Architecture_Map.md) is the whole brain, in one Obsidian-style notes file with wikilinks and tags.

- **140 nodes and 253 links.** They cover:
  - the Copilot app;
  - Copilot in Microsoft 365 apps;
  - Copilot Studio and Power Platform;
  - data sources and Microsoft IQ;
  - model choice;
  - Foundry;
  - admin and security, including Agent 365;
  - hybrid intelligence.
- **Licence tags on every node:**
  - Microsoft 365 Copilot licence
  - Copilot Chat (basic)
  - Copilot credits
  - Azure consumption
  - included with Microsoft 365 (Agent 365 core)
  - separate licence
- **Status tags:** Frontier, private preview, US only and Copilot+ PC required.
- **Integration types:** connectors, MCP, APIs, agent to agent, extensions and outbound.
- **Model hosting levels:** hosted by Microsoft, Microsoft subprocessor, or independent processor, and how Foundry differs.
- **Official links:** Microsoft Learn first, then Microsoft blogs and support pages.
- **Open questions:** anything still to confirm or watch is tracked as a [GitHub issue with the research label](https://github.com/thevalueadd/copilotbrain/issues?q=label%3Aresearch).

## Copilot Brain: the interactive map

**Live map:** [thevalueadd.github.io/copilotbrain/copilot-brain](https://thevalueadd.github.io/copilotbrain/copilot-brain/)

[`copilot-brain/index.html`](copilot-brain/index.html) is a single web page. To run it offline, download the `copilot-brain` folder and open `index.html` in a browser. It needs an internet connection for its fonts and the D3 library.

- **Sphere view or flat map:** drag to spin, scroll to zoom.
- **Click a node** to see its description, licence tags, every link to and from it, and the official Microsoft documentation.
- **Integration view** shows every connector, MCP, API, agent-to-agent, extension and outbound integration.
- **Find a node** to jump straight to it, and pick from five colour themes.

![Copilot Brain with Agent 365 selected](images/copilot-brain-agent-365.png)

Copilot Brain is built from the brain. When the brain changes, the map is updated to match, and both are logged in the change log.

## Using it

- **Read it** on GitHub, or in any Markdown editor.
- **Obsidian:** drop the file into a vault. Wikilinks and tags such as `#licence/copilot-credits` and `#integration/mcp` work straight away.
- **Build on it:** diagrams, posters, spreadsheets, decks, interactive maps or anything else, using any tool or AI model.

## Built with the brain

The Copilot Brain map lives here alongside the brain. Anything else people make from it, such as posters or spreadsheets, is shared separately.

If you've built something from it, open an issue with a link and we'll list it here.

## Contributing

Corrections and additions are welcome. Open an issue with the **Correction or addition** template. It asks for:
- the node;
- the change;
- a link to an official Microsoft source.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules the brain follows.

## Versioning

- **1.1, 1.2 and so on:** small additions and fixes.
- **2.0:** a big Microsoft change, such as a new licence model.

Every change is logged in [CHANGELOG.md](CHANGELOG.md).

## About me

I'm Alex Pearce, a Microsoft MVP since 2008. I built the Copilot Architectural Brain to give the community one place that shows how Microsoft AI fits together and how it's licensed.

- [LinkedIn](https://www.linkedin.com/in/ajp15)
- [Microsoft MVP profile](https://mvp.microsoft.com/en-US/mvp/profile/312d88ae-3c9a-e411-93f2-9cb65495d3c4)

## Licence

The brain is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE).

When you use or build on it, credit:

> Built from the Copilot Architectural Brain by Alex Pearce

Microsoft product names are trademarks of Microsoft and are not covered by this licence. The Copilot Architectural Brain logo is also outside the CC licence. The Microsoft product logos in `copilot-brain/logos` belong to Microsoft and are not covered by this licence.

This is a starting point, not legal advice.
