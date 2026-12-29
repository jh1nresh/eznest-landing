// OUTPUT's horizontal shop-to-shop walkthrough, adapted to a dependency-free iframe.
(() => {
  const {demoJobs, machineNames, drawings} = outputDemo;
  // Booked shop, two handoff steps, production, then completion.
  const storyDurations = [3800, 1500, 1700, 1100, 2400, 2500];
  // Show both sides of the network before cycling through the other job types.
  const jobs = demoJobs.slice();
  const incoming = jobs.findIndex(job => job.direction === 'incoming');
  if (incoming > 1) {
    const [firstPaidJob] = jobs.splice(incoming, 1);
    jobs.splice(1, 0, firstPaidJob);
  }
  const roles = document.querySelectorAll('[data-role-example]');
  const root = document.querySelector('#fig');
  const scene = document.querySelector('.scene');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let example = 0, phase = reduced.matches ? 5 : 0, paused = false, visible = false, timer;
  let remaining = storyDurations[phase], deadline = 0;
  const playing = () => !paused && !reduced.matches && visible && !document.hidden;
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const productArt = job => `output-art/${job.orderIcon === 'tshirts' ? 'print-v3/tshirts' : job.orderIcon === 'event-backdrop' ? 'print-v2/backdrop' : job.orderIcon === 'cards-icon' ? 'print-v2/cards' : 'print-v3/stickers'}.png`;
  function machineState(machine, target) {
    if (target && machine.allocation && phase >= 3) return phase === 5 ? 'done' : 'printing';
    return machine.state;
  }
  function machineArt(machine, target, index, work) {
    const working = work === 'busy' || work === 'printing';
    const id = `${target ? 'target' : 'source'}-${index}-`;
    // Keep mask references local to this machine in the same scene.
    const svg = drawings[`${machine.kind}-${working}`].replace(/id="([^"]+)"/g, `id="${id}$1"`).replace(/url\(#([^)]+)\)/g, `url(#${id}$1)`);
    const state = {busy:'busy', printing:'printing', done:'finished', ready:'idle', unsuited:'unsuitable'}[work];
    return `<div class="machineArt" role="img" aria-label="${esc(machineNames[machine.kind])}, ${state}">${svg}</div>`;
  }
  function fleet(machines, target) {
    return `<div class="fleet" data-count="${machines.length}">${machines.map((machine, index) => {
      const work = machineState(machine, target);
      return `<div class="fleetMachine" data-work="${work}" data-support="${['laminator','cutter'].includes(machine.kind)}">${machineArt(machine, target, index, work)}</div>`;
    }).join('')}</div>`;
  }
  // Keep each handoff readable even if someone arrives halfway through a cycle.
  const stories = {
    rush: {
      problem: 'Your next opening is in two days.',
      source: 'You take the order and share the job details.',
      match: 'Finds a shop that can print today.',
      result: 'Prints all 200. You keep the customer.',
    },
    capacity: {
      problem: 'Another shop needs a printer today.',
      source: 'Shares the sticker specs and deadline.',
      match: 'Matches the job to your printer.',
      result: 'You print the stickers and get paid.',
    },
    wide: {
      problem: 'Your printer is only 54 inches wide.',
      source: 'You handle the design and the customer.',
      match: 'Finds a wider printer.',
      result: 'Prints the backdrop in one piece.',
    },
    local: {
      problem: 'Your customer needs them in Los Angeles by Friday.',
      source: 'You send the artwork from Austin.',
      match: 'Finds a printer near the event.',
      result: 'Prints and delivers locally.',
    },
    small: {
      problem: 'You designed the cards but don’t have a press.',
      source: 'You get the customer’s approval.',
      match: 'Finds a digital press nearby.',
      result: 'Prints and trims the cards for you.',
    },
    merch: {
      problem: 'Your customer wants shirts. You don’t have a press.',
      source: 'You take the order and supply the art.',
      match: 'Finds a screen printer.',
      result: 'Prints the shirts for your shop.',
    },
  };
  const position = document.querySelector('.position');
  const dotsByJob = jobs.map(() => position.appendChild(document.createElement('i')));
  function arrow() {
    return `<div class="transfer" aria-hidden="true">
      <svg viewBox="0 0 44 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M2 8h39m-7-6 7 6-7 6"/>
      </svg>
    </div>`;
  }
  function caption(name, action) {
    return `<div class="handoff"><h4>${esc(name)}</h4><p>${esc(action)}</p></div>`;
  }
  function schedule(state) {
    return `<div class="schedule" data-state="${state}">
      <span class="slots" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
      <span>${state === 'full' ? 'Fully booked' : '1 slot open'}</span>
    </div>`;
  }
  function render() {
    const job = jobs[example];
    roles.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.roleExample === job.direction)));
    scene.dataset.example = job.id;
    scene.dataset.flow = job.direction;
    const story = stories[job.id] || {
      problem: job.sourceContext, source: job.tab, match: job.outputContext, result: job.targetContext,
    };
    const product = job.product.replace(/^a /, '').replace('vinyl stickers', 'stickers');
    const showSchedule = ['rush', 'capacity'].includes(job.id);
    const title = showSchedule ? `${product} due ${job.deadline}` : product;
    scene.innerHTML = `
      <div class="storyBrief"><div class="order">
        <img src="${productArt(job)}" alt="" width="84" height="68">
        <div><h3>${esc(title)}</h3><p>${esc(story.problem)}</p></div>
      </div></div>
      <div class="fleetStage">
        <div class="shop">${caption(job.sourceShop, story.source)}${fleet(job.sourceMachines, false)}${showSchedule ? schedule('full') : ''}</div>
        ${arrow()}
        <div class="output">
          ${caption('OUTPUT', story.match)}
          <div class="outputArt"><img src="output-art/print-v2/computer.png" width="112" height="112" alt=""></div>
        </div>
        ${arrow()}
        <div class="shop">${caption(job.targetShop, story.result)}${fleet(job.targetMachines, true)}${showSchedule ? schedule('ready') : ''}</div>
      </div>`;
    dotsByJob.forEach((dot, index) => dot.toggleAttribute('data-current', index === example));
    document.querySelector('.currentExample').textContent = job.tab;
    setPhase();
  }
  // Update just the next step. Rebuilding every SVG would restart the busy rollers.
  function setPhase() {
    scene.dataset.phase = phase;
    const [source, match, destination] = scene.querySelectorAll('.shop, .output');
    source.dataset.active = phase === 0;
    match.dataset.active = phase === 1 || phase === 2;
    destination.dataset.active = phase >= 3;
    const [send, receive] = scene.querySelectorAll('.transfer');
    send.dataset.active = phase === 1;
    receive.dataset.active = phase === 2;
    destination.querySelectorAll('.fleetMachine').forEach((node, index) => {
      const machine = jobs[example].targetMachines[index];
      const work = machineState(machine, true);
      if (work === node.dataset.work) return;
      node.dataset.work = work;
      node.innerHTML = machineArt(machine, true, index, work);
      const booking = destination.querySelector('.schedule');
      if (booking && machine.allocation) {
        booking.dataset.state = work;
        booking.lastElementChild.textContent = work === 'printing'
          ? `Printing ${machine.allocation}` : `${machine.allocation} printed`;
      }
    });
    clearTimeout(timer);
    timer = null;
    remaining = storyDurations[phase];
    syncMotion();
  }
  function syncMotion() {
    root.dataset.running = playing();
    root.querySelectorAll('.machine').forEach(el => { el.dataset.running = playing(); });
    if (!playing()) {
      if (timer != null) remaining = Math.max(0, deadline - performance.now());
      clearTimeout(timer);
      timer = null;
      return;
    }
    if (timer != null) return;
    deadline = performance.now() + remaining;
    timer = setTimeout(() => {
      if (phase === 5) showExample((example + 1) % jobs.length);
      else { phase++; setPhase(); }
    }, remaining);
  }
  function showExample(index) {
    example = index;
    phase = reduced.matches ? 5 : 0;
    render();
  }
  roles.forEach(button => button.addEventListener('click', () => {
    const index = jobs.findIndex(job => job.direction === button.dataset.roleExample);
    if (index >= 0) showExample(index);
  }));
  document.querySelectorAll('[data-direction]').forEach(button => button.addEventListener('click', () => {
    showExample((example + Number(button.dataset.direction) + jobs.length) % jobs.length);
  }));
  const motion = document.querySelector('.motionControl');
  motion.addEventListener('click', () => {
    paused = !paused;
    motion.textContent = paused ? 'Play animation' : 'Pause animation';
    motion.setAttribute('aria-pressed', String(paused));
    syncMotion();
  });
  document.addEventListener('visibilitychange', syncMotion);
  reduced.addEventListener('change', () => { phase = reduced.matches ? 5 : 0; render(); });
  new IntersectionObserver(entries => { visible = entries[0].isIntersecting; syncMotion(); }, {threshold: .15}).observe(root);
  render();
})();
