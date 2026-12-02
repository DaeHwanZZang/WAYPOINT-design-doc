(() => {
  const width = 1100;
  const mainY = 247;
  const bypassY = 445;
  const mainQueueY = mainY - 27;
  const bypassGateY = bypassY - 27;
  const bypassHoldX = 245;
  const bypassGateX = 303;
  const fmsDockX = 47;
  const queueX = [303, 260, 217, 174, 131];
  const fmsExitLaneX = 1011;
  const queueReady = 2.6;
  const dockY = [104, 174, 244, 314, 384];
  const order = [2, 1, 3, 0, 4];
  const robots = order.flatMap(row => [0, 1].map(side => ({
    id: 1 + row + side * 5, row, side,
  })));

  function point(side, x, y) {
    return [side ? width - x : x, y];
  }

  function drive(track, end, speed) {
    const start = track.at(-1);
    const distance = Math.hypot(end[0] - start.x, end[1] - start.y);
    track.push({ x: end[0], y: end[1], time: start.time + distance / speed, state: "moving" });
  }

  function wait(track, time, state) {
    track.push({ ...track.at(-1), time, state });
  }

  function independentTracks() {
    return robots.map((robot, index) => {
      const { side, row } = robot;
      const [x, y] = point(side, 81, dockY[row]);
      const track = [{ x, y, time: 0, state: "ready" }];
      const usesBypass = Math.abs(y - bypassY) < Math.abs(y - mainY) &&
        Math.abs(y + 30 - bypassY) < Math.abs(y + 30 - mainY);
      const route = usesBypass ? "bypass" : "main";
      const lane = usesBypass ? bypassY : mainY;
      wait(track, 0.35 + index * 0.08, "ready");

      if (usesBypass) {
        drive(track, point(side, 228, y), 145);
        drive(track, point(side, 228, lane), 145);
        drive(track, point(side, 523, lane), 145);
      } else if (row === 2) {
        drive(track, point(side, 523, lane), 170);
        wait(track, 3.45 + side * 0.30, "blocked");
        drive(track, point(side, 480, lane), 95);
        wait(track, 4.65 + side * 0.22, "blocked");
        drive(track, point(side, 516, lane), 105);
        wait(track, 5.75 + side * 0.20, "blocked");
        drive(track, point(side, 492, lane), 80);
        wait(track, 6.45 + side * 0.20, "blocked");
        drive(track, point(side, 523, lane), 92);
      } else {
        const [join, first, retry] = {
          0: [[215, 159], [289, 197], [312, 213]],
          1: [[250, 247], [400, 247], [436, 247]],
          3: [[200, 315], [278, 290], [303, 279]],
        }[row];
        drive(track, point(side, ...join), 132);
        drive(track, point(side, ...first), 123);
        wait(track, 4.1 + index * 0.12, "waiting");
        drive(track, point(side, ...retry), 82);
        wait(track, 6.0 + index * 0.10, "waiting");
        drive(track, point(side, first[0] + 10, first[1]), 77);
        wait(track, 7.5 + index * 0.12, "waiting");
        drive(track, point(side, ...retry), 83);
      }
      wait(track, 10, row === 2 || usesBypass ? "blocked" : "waiting");
      return { ...robot, route, track };
    });
  }

  function fmsTracks(stage) {
    const available = { main: 3.7, bypass: 0 };
    const queue = [0, 1].flatMap(side => dockY.map((y, row) => {
      const [x] = point(side, fmsDockX, y);
      const queueY = side ? mainY + 27 : mainQueueY;
      const track = [{ x, y, time: 0, state: "ready" }];
      wait(track, 0.24 + row * 0.08, "ready");
      drive(track, point(side, queueX[row], queueY), 145);
      wait(track, queueReady, "waiting");
      return { id: row + 1 + side * 5, row, side, queueY, track };
    }));

    const alternating = dockY.flatMap((_, row) => [row + 1, row + 6]);
    // The forecast storyboard reroutes the last two robots from each queue.
    const bypassOrder = [5, 10, 4, 9];
    const dispatch = stage === 3
      ? [["bypass", bypassOrder], ["main", alternating.filter(id => !bypassOrder.includes(id))]]
      : [["main", alternating]];

    for (const [route, ids] of dispatch) {
      ids.forEach((id, sequence) => {
        const robot = queue[id - 1];
        const { track, row, side, queueY } = robot;
        const bypass = route === "bypass";
        const lane = bypass ? bypassY : mainY;
        const gateY = bypass ? (side ? bypassY + 27 : bypassGateY) : queueY;
        if (bypass) {
          wait(track, 3.25 + sequence * 0.45, "waiting");
          drive(track, point(side, queueX[row], gateY), 205);
          if (row === 3) {
            drive(track, point(side, bypassHoldX, gateY), 235);
            wait(track, Math.max(available.bypass - 0.24, track.at(-1).time + 0.16), "waiting");
          }
          drive(track, point(side, bypassGateX, gateY), 235);
        } else if (row > 0) {
          wait(track, available.main - 0.24, "waiting");
          drive(track, point(side, 303, gateY), 235);
        }
        const entry = Math.max(available[route], track.at(-1).time + 0.16);
        wait(track, entry, "waiting");
        drive(track, point(side, 340, lane), 250);
        drive(track, point(side, 760, lane), 250);
        drive(track, point(side, 798, gateY), 250);
        const exit = track.at(-1).time;
        available[route] = exit + 0.3;
        drive(track, point(side, fmsExitLaneX, gateY), 250);
        drive(track, point(side, fmsExitLaneX, dockY[row] + 30), 250);
        drive(track, point(side, width - fmsDockX, dockY[row] + 30), 250);
        Object.assign(robot, { route, entry, exit });
      });
    }
    return queue;
  }

  function position(track, time) {
    const next = track.findIndex(frame => frame.time > time);
    if (next < 0) {
      const last = track.at(-1);
      return { ...last, state: last.state === "moving" ? "done" : last.state };
    }
    const a = track[next - 1];
    const b = track[next];
    const fraction = (time - a.time) / (b.time - a.time);
    return { x: a.x + (b.x - a.x) * fraction, y: a.y + (b.y - a.y) * fraction, state: b.state };
  }

  const fmt = id => String(id).padStart(2, "0");
  const zone = (name, y) =>
    `<rect class="fleet-zone" data-zone="${name}" x="340" y="${y - 20}" width="420" height="40" rx="5"/>`;

  const queueMarkers = `
    <g class="fleet-node">${[0, 1].map(side => queueX.map((x, index) => {
      const [cx, cy] = point(side, x, side ? mainY + 27 : mainQueueY);
      return `<circle data-queue-slot="${index + 1}" data-side="${side}" cx="${cx}" cy="${cy}" r="11"/>
        <text x="${cx}" y="${cy - 19}" text-anchor="middle">${index + 1}</text>`;
    }).join("")).join("")}
    </g>`;

  const bypassMarkers = `
    <g class="fleet-node">${[0, 1].map(side => [bypassGateX, bypassHoldX].map((x, index) => {
      const [cx, cy] = point(side, x, side ? bypassY + 27 : bypassGateY);
      return `<circle data-bypass-slot="${index + 1}" data-side="${side}" cx="${cx}" cy="${cy}" r="11"/>
        <text x="${cx}" y="${cy - 19}" text-anchor="middle">${index + 1}</text>`;
    }).join("")).join("")}</g>`;

  const snapshots = { 1: 9.5, 2: 3.1, 3: 6.2 };

  for (const root of document.querySelectorAll("[data-fleet-stage]")) {
    const stage = Number(root.dataset.fleetStage);
    const snapshot = snapshots[stage];
    const tracks = stage === 1 ? independentTracks() : fmsTracks(stage);
    const end = Math.max(...tracks.map(({ track }) => track.at(-1).time));
    const map = root.querySelector("svg");
    const dockX = stage === 1 ? 81 : fmsDockX;
    map.insertAdjacentHTML("beforeend", `
      <rect class="fleet-floor" width="1100" height="510" rx="14"/>
      <g class="fleet-shelf">
        <rect x="340" y="64" width="420" height="155" rx="8"/>
        <rect x="340" y="275" width="420" height="141" rx="8"/>
        <rect x="340" y="474" width="420" height="22" rx="5"/>
      </g>
      <g class="fleet-map-label" text-anchor="middle">
        <text x="105" y="49">서쪽 작업장</text><text x="995" y="49">동쪽 작업장</text>
        <text x="550" y="142">적재 선반</text><text x="550" y="194">주 통로</text>
        <text x="550" y="392">우회 통로</text>
      </g>
      <path class="fleet-route" d="M220 ${mainY}H880 M220 ${bypassY}H880"/>
      ${stage > 1 ? zone("main", mainY) + zone("bypass", bypassY) + queueMarkers : ""}
      ${stage === 3 ? bypassMarkers : ""}
      <g class="fleet-docks">${dockY.flatMap(y => [dockX, width - dockX].map(x => `<circle cx="${x}" cy="${y}" r="20"/><circle cx="${x}" cy="${y+30}" r="8"/>`)).join("")}</g>
      ${tracks.map(robot => `<g class="fleet-robot" data-robot="${robot.id}">
        <rect x="-18" y="-13" width="36" height="26" rx="6"/>
        <text x="0" y="5" text-anchor="middle">${fmt(robot.id)}</text>
      </g>`).join("")}
    `);
    const elements = new Map([...map.querySelectorAll("[data-robot]")].map(el => [Number(el.dataset.robot), el]));
    const zones = [...map.querySelectorAll("[data-zone]")];
    const status = root.querySelector("output");
    const slider = root.querySelector("input");
    const play = root.querySelector("[data-play]");
    slider.max = Math.ceil(end * 100) / 100;
    let time = snapshot;
    let frame = null;
    let startedAt = 0;

    function draw(t) {
      let completed = 0;
      const occupied = {};
      for (const robot of tracks) {
        const state = position(robot.track, t);
        const el = elements.get(robot.id);
        el.setAttribute("transform", `translate(${state.x} ${state.y})`);
        el.dataset.state = state.state;
        el.classList.toggle("fleet-robot-bypass", robot.route === "bypass" && state.state === "moving");
        if (state.state === "done") completed++;
        if (robot.entry <= t && t < robot.exit) occupied[robot.route] = fmt(robot.id);
      }
      for (const el of zones) el.classList.toggle("is-occupied", Boolean(occupied[el.dataset.zone]));
      const label = stage === 1
        ? (t < 3.1 ? "8대는 주 통로로, 05번과 10번은 가까운 아래쪽 통로로 향합니다."
          : t < 7.3 ? "03번과 08번이 정지와 후진을 반복하고, 주 통로 양쪽에 후속 로봇이 몰립니다."
            : "주 통로에서 2대가 맞서고 6대가 대기합니다. 아래쪽 통로에서도 05번과 10번이 멈췄습니다.")
        : t < queueReady ? "양쪽에서 5대씩 주 통로 대기 위치로 이동합니다."
          : t < (stage === 3 ? 3.25 : 3.7) ? "서쪽 5대와 동쪽 5대가 모두 주 통로 앞에서 대기합니다."
            : [stage === 3 && t < 5.6 && "뒤에서부터 우회 · 서쪽 05→04번 / 동쪽 10→09번",
              occupied.main && `주 통로 ${occupied.main}번 허가`,
              occupied.bypass && `우회 통로 ${occupied.bypass}번 허가`,
              `도착 ${completed}/10대`].filter(Boolean).join(" · ");
      status.value = label;
      slider.value = t;
    }

    function pause() {
      if (frame !== null) cancelAnimationFrame(frame);
      frame = null;
      play.textContent = "재생";
    }

    function advance(now) {
      time = Math.max(0, Math.min(end, (now - startedAt) / 900));
      draw(time);
      if (time < end) frame = requestAnimationFrame(advance);
      else pause();
    }

    play.addEventListener("click", () => {
      if (frame !== null) {
        pause();
        return;
      }
      if (time >= end || root.dataset.played !== "true") time = 0;
      root.dataset.played = "true";
      startedAt = performance.now() - time * 900;
      play.textContent = "일시정지";
      frame = requestAnimationFrame(advance);
    });

    root.querySelector("[data-reset]").addEventListener("click", () => {
      pause();
      time = 0;
      draw(time);
    });

    slider.addEventListener("input", () => {
      pause();
      root.dataset.played = "true";
      time = Math.min(end, Number(slider.value));
      draw(time);
    });

    let previousTime;
    window.addEventListener("beforeprint", () => {
      pause();
      previousTime = time;
      draw(snapshot);
    });
    window.addEventListener("afterprint", () => draw(previousTime ?? time));
    draw(time);
  }
})();
