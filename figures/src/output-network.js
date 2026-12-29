// OUTPUT's horizontal shop-to-shop walkthrough, adapted to a dependency-free iframe.
(() => {
  const {demoJobs, machineNames, storyDurations, drawings} = outputDemo;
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
  const playing = () => !paused && !reduced.matches && visible && !document.hidden;
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const productArt = job => `output-art/${job.orderIcon === 'tshirts' ? 'print-v3/tshirts' : job.orderIcon === 'event-backdrop' ? 'print-v2/backdrop' : job.orderIcon === 'cards-icon' ? 'print-v2/cards' : 'print-v3/stickers'}.png`;
  function fleet(machines, target) {
    return `<div class="fleet" data-count="${machines.length}">${machines.map((machine, index) => {
      const assigned = target && phase >= 3 && machine.allocation;
      const working = machine.state === 'busy' || (assigned && phase < 5);
      // React-generated IDs must be unique for each machine in the same scene.
      const svg = drawings[`${machine.kind}-${Boolean(working)}`].replace(/id="([^"]+)"/g, (_, id) => `id="${target ? 'target' : 'source'}-${index}-${id}"`).replace(/url\(#([^)]+)\)/g, (_, id) => `url(#${target ? 'target' : 'source'}-${index}-${id})`);
      return `<div class="fleetMachine" data-support="${['laminator','cutter'].includes(machine.kind)}"><div class="machineArt" role="img" aria-label="${esc(machineNames[machine.kind])}">${svg}</div></div>`;
    }).join('')}</div>`;
  }
  const summary = {
    rush: 'A partner prints. You keep the customer.',
    capacity: 'Get paid to print for another shop.',
    wide: 'A partner with a wider printer takes the job.',
    local: 'A shop near the event prints and delivers.',
    small: 'You design the cards. A partner prints them.',
    merch: 'Offer shirts without buying a press.',
  };
  const position = document.querySelector('.position');
  const dotsByJob = jobs.map(() => position.appendChild(document.createElement('i')));
  function dots(active) { return `<div class="transfer" data-active="${active}" aria-hidden="true"><i></i><i></i><i></i></div>`; }
  function render() {
    const job = jobs[example];
    roles.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.roleExample === job.direction)));
    scene.dataset.phase = phase;
    scene.dataset.example = job.id;
    scene.dataset.flow = job.direction;
    const product = job.product.replace(/^a /, '').replace('vinyl stickers', 'stickers');
    const title = job.id === 'rush' ? `${product} due ${job.deadline}` : product;
    scene.innerHTML = `
      <div class="storyBrief"><div class="order">
        <img src="${productArt(job)}" alt="" width="84" height="68">
        <div><h3>${esc(title)}</h3><p>${esc(summary[job.id] || job.targetContext)}</p></div>
      </div></div>
      <div class="fleetStage">
        <div class="shop" data-active="${phase === 0}"><h4>${esc(job.sourceShop)}</h4>${fleet(job.sourceMachines, false)}</div>
        ${dots(phase === 1)}
        <div class="output" data-active="${phase === 1 || phase === 2}">
          <h4>OUTPUT</h4>
          <div class="outputArt"><img src="output-art/print-v2/computer.png" width="112" height="112" alt=""></div>
        </div>
        ${dots(phase === 2 || phase === 3)}
        <div class="shop" data-active="${phase >= 3}"><h4>${esc(job.targetShop)}</h4>${fleet(job.targetMachines, true)}</div>
      </div>`;
    dotsByJob.forEach((dot, index) => dot.toggleAttribute('data-current', index === example));
    document.querySelector('.currentExample').textContent = job.tab;
    syncMotion();
  }
  function syncMotion() {
    root.dataset.running = playing();
    root.querySelectorAll('.machine').forEach(el => { el.dataset.running = playing(); });
    clearTimeout(timer);
    if (playing()) timer = setTimeout(() => {
      if (phase === 5) { example = (example + 1) % jobs.length; phase = 0; }
      else phase++;
      render();
    }, storyDurations[phase]);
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
