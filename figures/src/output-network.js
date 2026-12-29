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
      const action = machine.kind === 'cutter' ? 'Cutting' : machine.kind === 'laminator' ? 'Laminating' : machine.kind === 'design' ? 'Designing' : 'Printing';
      const status = assigned ? `${phase === 5 ? 'Ready' : action} · ${machine.allocation}` : machine.note || (working ? action : 'Available');
      // React-generated IDs must be unique for each machine in the same scene.
      const svg = drawings[`${machine.kind}-${Boolean(working)}`].replace(/id="([^"]+)"/g, (_, id) => `id="${target ? 'target' : 'source'}-${index}-${id}"`).replace(/url\(#([^)]+)\)/g, (_, id) => `url(#${target ? 'target' : 'source'}-${index}-${id})`);
      return `<div class="fleetMachine" data-support="${['laminator','cutter'].includes(machine.kind)}"><div class="machineArt">${svg}</div><span class="machineName">${esc(machineNames[machine.kind])}</span><span class="machineCaption" data-working="${Boolean(working)}" data-assigned="${Boolean(assigned)}"><i aria-hidden="true"></i>${esc(status)}</span></div>`;
    }).join('')}</div>`;
  }
  function bubble(text, active) { return `<p class="contextBubble" data-active="${active}"><span>${esc(text)}</span></p>`; }
  function dots(active) { return `<div class="transfer" data-active="${active}" aria-hidden="true"><i></i><i></i><i></i></div>`; }
  function render() {
    const job = jobs[example];
    roles.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.roleExample === job.direction)));
    scene.dataset.phase = phase;
    scene.dataset.example = job.id;
    scene.innerHTML = `<div class="storyBrief"><div class="order"><img src="${productArt(job)}" alt="" width="84" height="68"><h3>A customer needs <mark>${esc(job.product)}</mark> in <mark data-kind="where">${esc(job.destination)}</mark> by <mark data-kind="when">${esc(job.deadline)}</mark>.</h3></div></div><div class="fleetStage"><div class="shop"><h4>${esc(job.sourceShop)}</h4>${bubble(job.sourceContext, phase === 0)}${fleet(job.sourceMachines, false)}</div>${dots(phase === 1)}<div class="output" data-awake="${phase > 0}"><h4>OUTPUT</h4>${bubble(job.outputContext, phase === 1 || phase === 2)}<div class="outputArt"><img src="output-art/print-v2/computer.png" width="180" height="180" alt=""></div></div>${dots(phase === 2 || phase === 3)}<div class="shop"><h4>${esc(job.targetShop)}</h4>${bubble(job.targetContext, phase >= 3)}${fleet(job.targetMachines, true)}</div></div>`;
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
