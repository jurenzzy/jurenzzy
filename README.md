# Software that keeps up with the real world

I'm Jure Martinić, a software engineer at Abysalto in Split, Croatia, and a master's student in computer science at FESB.

**[Website and blog](https://jurenzzy.github.io)** &emsp; [LinkedIn](https://www.linkedin.com/in/jure-martini%C4%87-4485182b4) &emsp; [jmarti02@fesb.hr](mailto:jmarti02@fesb.hr)

## Pick a box and the robot will fetch it

<!-- warehouse:start -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/board/1-dark.svg">
  <img src="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/board/1-light.svg" width="100%" alt="A warehouse seen from above. A robot takes box B1 from the rack to the outbound pallet.">
</picture>

<p align="center">
<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A4&amp;body=Press+Create+and+the+robot+will+fetch+box+A4.+This+issue+closes+by+itself."><kbd><br>&nbsp;A4&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A3&amp;body=Press+Create+and+the+robot+will+fetch+box+A3.+This+issue+closes+by+itself."><kbd><br>&nbsp;A3&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A2&amp;body=Press+Create+and+the+robot+will+fetch+box+A2.+This+issue+closes+by+itself."><kbd><br>&nbsp;A2&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+A1&amp;body=Press+Create+and+the+robot+will+fetch+box+A1.+This+issue+closes+by+itself."><kbd><br>&nbsp;A1&nbsp;<br><br></kbd></a>&emsp; <kbd><br>&nbsp;<s>B1</s>&nbsp;<br><br></kbd>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B2&amp;body=Press+Create+and+the+robot+will+fetch+box+B2.+This+issue+closes+by+itself."><kbd><br>&nbsp;B2&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B3&amp;body=Press+Create+and+the+robot+will+fetch+box+B3.+This+issue+closes+by+itself."><kbd><br>&nbsp;B3&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B4&amp;body=Press+Create+and+the+robot+will+fetch+box+B4.+This+issue+closes+by+itself."><kbd><br>&nbsp;B4&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B5&amp;body=Press+Create+and+the+robot+will+fetch+box+B5.+This+issue+closes+by+itself."><kbd><br>&nbsp;B5&nbsp;<br><br></kbd></a>&nbsp;<a href="https://github.com/jurenzzy/jurenzzy/issues/new?title=pick%3A+B6&amp;body=Press+Create+and+the+robot+will+fetch+box+B6.+This+issue+closes+by+itself."><kbd><br>&nbsp;B6&nbsp;<br><br></kbd></a>
</p>

<p align="center">Click a box, press <b>Create</b>, and refresh this page in a minute.<br>
1 box delivered, 9 still on the racks. Latest picks: <a href="https://github.com/jurenzzy">jurenzzy</a> (B1).</p>
<!-- warehouse:end -->

<details>
<summary>How it works</summary>
<br>

Each button opens a short GitHub issue. When you press Create, a [GitHub Action](.github/workflows/warehouse.yml) plans the shortest route along the floor lines, redraws the scene as an animated SVG and closes the issue.

The [whole game](warehouse/warehouse.py) is one Python file with no dependencies. I wrote about it [on my blog](https://jurenzzy.github.io/blog/a-warehouse-on-my-github-profile/).

</details>

## About me

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/assets/story-dark.svg">
  <img src="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/assets/story-light.svg" width="100%" alt="A bus drives along my route so far. 2017, first code at a coding school. 2020, bus tracker, 4th in Croatia. 2025, Java backend at Abysalto. 2026, digital twin, my bachelor's thesis. Next stop in 2028, a master's degree.">
</picture>
</p>

At 16 I built live bus tracking for Split, because the city had none. I did all of it myself: the GPS hardware, the web app and the map. It came 4th in Croatia and earned me a direct place at university.

I still like problems where software has to keep up with the real world. That is how my bachelor's thesis ended up with a cardboard box on my desk and its copy in a simulated warehouse.

- **At work:** Java, Spring Boot, REST APIs and IBM Db2
- **Simulation and vision:** NVIDIA Isaac Sim, OpenUSD, OpenCV and MQTT
- **Also:** Python, C#, React, Docker and Arduino

## Projects

### [Digital twin of a warehouse slot](https://github.com/jurenzzy/digital-twin-warehouse)

<p><img src="assets/twin.gif" width="100%" alt="Left, a camera view of a cardboard box with a printed marker. Right, the same box in NVIDIA Isaac Sim. When the real box is removed, the simulated one disappears."></p>

A real box on my desk and its copy in NVIDIA Isaac Sim that stay in step, in both directions. Take the real box away, and the simulation follows in 1.5 seconds on average. My bachelor's thesis, built with Python, OpenCV and MQTT.

[How it works and what I measured](https://jurenzzy.github.io/projects/digital-twin-warehouse/)

### [Which floor is the robot driving on?](https://github.com/jurenzzy/Uvod-u-podatkovnu-znanost-projekt)

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/assets/floors-dark.svg">
  <img src="https://raw.githubusercontent.com/jurenzzy/jurenzzy/main/assets/floors-light.svg" width="100%" alt="The same robot on four floors, shaking with real recordings. The model recognises soft tiles with a score of 0.80, wood 0.62, concrete 0.57 and carpet 0.04.">
</picture>
</p>

Recognising eight floor surfaces from a robot's motion sensor. The robots shake with real recordings, and the number says how well the model recognises each floor, where 1 is perfect. A team course project, built with Python, pandas and scikit-learn.

[Why a score of 0.89 was too good to be true](https://jurenzzy.github.io/projects/floor-recognition/)

### More projects

- **[AeroKING](https://github.com/jurenzzy/flight-finder-app)** finds low-cost flights through the Amadeus API and remembers repeated searches. Java, Spring Boot, WebFlux, React and Docker.
- **[BusStopSplit](https://github.com/jurenzzy/BusStopSplit-infokup)** shows Split's buses live on a map. 4th place in Croatia in 2020. C#, ASP.NET, SignalR and Arduino.
- **[DLSS 5 image comparison](https://github.com/jurenzzy/Racunalna-grafika-seminar)** measures what changes in a game image when DLSS 5 is on. Python, with L. Nedoklan.

More about all of them on [my website](https://jurenzzy.github.io/projects/).
