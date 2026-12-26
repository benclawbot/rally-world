# V81 extreme-weather preview

The live public game preserves V80 outside the optional preview.

- [Tornado scenario](https://fir-pass-rally.benclawbot.chatgpt.site/?mode=world&extremeV81=1&storm=tornado&view=roof)
- [Sandstorm scenario](https://fir-pass-rally.benclawbot.chatgpt.site/?mode=world&extremeV81=1&storm=haboob&view=roof)
- [Regular Rally World](https://fir-pass-rally.benclawbot.chatgpt.site/?v=81)

The authored scenario links start in the real Open World with normal vehicle controls. Weather progresses in simulation time, and the override is not saved to the regular game. The preview can also be explored without a forced scenario using `?mode=world&extremeV81=1`.

![Tornado gameplay](tornado-gameplay.png)

![Sandstorm gameplay](sandstorm-gameplay.png)

The tornado uses a curved vortex, rotating inflow/updraft, condensation, dust and an irregular connected parent storm canopy. The haboob uses a terrain-following density front with rolling billows, shallow wake, suspended dust and near-ground moving grit. Amber reflections are produced by storm-aware environment-probe radiance, not by recoloring vehicle paint. One bounded low-resolution volume and one depth-aware composite, with no new rendering pass in clear weather. This is a real-time artistic approximation, not a full CFD simulation.

[Independent matched visual and regression QA](QA.md). The tested visual runtime is SHA-256 `1410bdd57dc4d30f4627bc8c28487f276c9040012675aa38b48c293ce566364a`; the release adds only the gated launch scenarios. Default active storm, clear Open World and WRC were pixel-identical in the matched native visual tests. Native software timings are not physical GPU FPS.

The release additionally passes 14 navigation checks (preview flags clear when leaving for WRC or an arbitrary spawn), and 10 real-geography entry cases: eight normal/invalid/other modes are unchanged, both authored scenarios advance time and neither writes the preview clock to persistent storage. [Entry checks](../../tools/extreme-weather-v81/qa/entry-test-release.json).

[Regenerate from V80 and run tests](../../tools/extreme-weather-v81/README.md).

## References
- [TwisterForge](https://jiongchen.github.io/files/tornado-paper.pdf)
- [NOAA tornadoes](https://www.noaa.gov/education/resource-collections/weather-atmosphere/tornadoes)
- [Haboob density-current dust-uplift study](https://research.manchester.ac.uk/en/publications/large-eddy-simulation-of-dust-uplift-by-a-haboob-density-current/)
- [Haboob simulations, JGR](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2018JD028486)
- [NVIDIA GPU Gems: high-speed screen particles](https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-23-high-speed-screen-particles)

All new storm source is locally authored and uses existing game assets.
