# Jure Martinić

Software engineer at Abysalto in Split, Croatia, and a master's student in computer science at FESB, University of Split. At work I build Java and Spring Boot APIs. At university I connect real objects to simulated ones.

**The warehouse below works. Choose a box and the robot will fetch it.**

<!-- warehouse:start -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/board/0-dark.svg">
  <img src="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/board/0-light.svg" width="100%" alt="A warehouse seen from above. A robot takes box B3 from the rack to the outbound pallet.">
</picture>

<p align="center">
<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A1&amp;body=Press+Create+and+the+robot+will+fetch+box+A1.+This+issue+closes+by+itself."><kbd>&nbsp;A1&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A2&amp;body=Press+Create+and+the+robot+will+fetch+box+A2.+This+issue+closes+by+itself."><kbd>&nbsp;A2&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A3&amp;body=Press+Create+and+the+robot+will+fetch+box+A3.+This+issue+closes+by+itself."><kbd>&nbsp;A3&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A4&amp;body=Press+Create+and+the+robot+will+fetch+box+A4.+This+issue+closes+by+itself."><kbd>&nbsp;A4&nbsp;</kbd></a><br>
<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B1&amp;body=Press+Create+and+the+robot+will+fetch+box+B1.+This+issue+closes+by+itself."><kbd>&nbsp;B1&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B2&amp;body=Press+Create+and+the+robot+will+fetch+box+B2.+This+issue+closes+by+itself."><kbd>&nbsp;B2&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B3&amp;body=Press+Create+and+the+robot+will+fetch+box+B3.+This+issue+closes+by+itself."><kbd>&nbsp;B3&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B4&amp;body=Press+Create+and+the+robot+will+fetch+box+B4.+This+issue+closes+by+itself."><kbd>&nbsp;B4&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B5&amp;body=Press+Create+and+the+robot+will+fetch+box+B5.+This+issue+closes+by+itself."><kbd>&nbsp;B5&nbsp;</kbd></a> <a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B6&amp;body=Press+Create+and+the+robot+will+fetch+box+B6.+This+issue+closes+by+itself."><kbd>&nbsp;B6&nbsp;</kbd></a>
</p>

<p align="center">Nobody has sent the robot yet, so this is a test run. Yours will be the first pick.</p>
<!-- warehouse:end -->

<details>
<summary>How it works</summary>
<br>

Each button opens a short GitHub issue. Press **Create**, and a [GitHub Action](.github/workflows/warehouse.yml) plans the shortest route along the floor lines, redraws the scene as an animated SVG and closes the issue. It usually takes less than a minute, then you can refresh this page.

The [whole program](warehouse/warehouse.py) is one Python file with no dependencies.

</details>

## Projects

### [Digital twin of a warehouse slot](https://github.com/jurenzzy/digital-twin-warehouse)

<p><img src="assets/twin.gif" width="100%" alt="Left, a camera view of a cardboard box with a printed marker. Right, the same box in NVIDIA Isaac Sim. When the real box is removed, the simulated one disappears."></p>

A real box on my desk and a simulated one in NVIDIA Isaac Sim that stay in step, in both directions. A camera notices when the box is added or removed and the scene follows. Change the scene, and an indicator next to the real slot tells you what to do.

Over 30 changes each way, the real box reached the simulation in 1.5 seconds on average, and the simulation reached the indicator in 0.05 seconds. This was my bachelor's thesis.

Built with Python, Isaac Sim, OpenUSD, OpenCV and MQTT.

### [Which floor is the robot driving on?](https://github.com/jurenzzy/Uvod-u-podatkovnu-znanost-projekt)

Recognising eight floor surfaces from a robot's motion sensor. With a random split the model looks excellent, with a macro F1 of 0.89. On recordings it has never seen, the same setup scores 0.38, because it learned to recognise the recording and not the floor. Without the misleading features it reaches 0.46 on unseen recordings.

A team course project, built with Python, pandas and scikit-learn.

### More

- [**AeroKING**](https://github.com/juremartinic02/flight-finder-app) searches flights through the Amadeus API and caches repeated searches. Spring Boot, WebFlux, React and Docker.
- [**BusStopSplit**](https://github.com/juremartinic02/BusStopSplit-infokup) showed Split's buses live on a map, from the GPS hardware to the web app. 4th place at Croatia's national software competition in 2020.
- [**DLSS 5 image comparison**](https://github.com/jurenzzy/Racunalna-grafika-seminar) measures how much a game image changes when DLSS 5 is on. Made for a seminar paper with L. Nedoklan.

## Contact

[LinkedIn](https://www.linkedin.com/in/jure-martini%C4%87-4485182b4) or [jmarti02@fesb.hr](mailto:jmarti02@fesb.hr)
