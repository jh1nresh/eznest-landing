export type MachineKind = 'vinyl' | 'superwide' | 'cutter' | 'laminator' | 'sheetfed' | 'design' | 'screenpress';
export type FleetMachine = {
  id: string;
  kind: MachineKind;
  state: 'busy' | 'ready' | 'unsuited';
  note?: string;
  allocation?: number;
};
export type DemoJob = {
  id: string;
  tab: string;
  icon: string;
  orderIcon: string;
  product: string;
  destination: string;
  deadline: string;
  quantity: number;
  unit: string;
  direction: 'outgoing' | 'incoming';
  sourceShop: string;
  sourceContext: string;
  sourceMachines: readonly FleetMachine[];
  outputContext: string;
  targetShop: string;
  targetContext: string;
  targetMachines: readonly FleetMachine[];
};
export const machineNames: Record<MachineKind, string> = {
  vinyl: 'Printer', superwide: 'Superwide printer', cutter: 'Flatbed cutter',
  laminator: 'Laminator', sheetfed: 'Digital press', design: 'Design studio', screenpress: 'Screen-print press',
};
function smallShop(printer: Omit<FleetMachine, 'id' | 'kind'>, allBooked = false): FleetMachine[] {
  const finishing = allBooked ? { state: 'busy' as const, note: 'Booked 2 days' } : { state: 'ready' as const };
  return [
    { id: 'printer', kind: 'vinyl', ...printer },
    { id: 'laminator', kind: 'laminator', ...finishing },
    { id: 'cutter', kind: 'cutter', ...finishing },
  ];
}

/** Illustrative jobs and schedules, not live shop availability. */
export const demoJobs: readonly DemoJob[] = [
  {
    id: 'rush', tab: 'A rush order', icon: 'rush-icon', orderIcon: 'vinyl-stickers',
    product: '200 vinyl stickers', destination: 'Austin', deadline: 'tomorrow',
    quantity: 200, unit: 'stickers', direction: 'outgoing',
    sourceShop: 'Your shop', sourceContext: 'All three machines are booked for two days.',
    sourceMachines: smallShop({ state: 'busy', note: 'Booked 2 days' }, true),
    outputContext: 'OUTPUT finds a shop with time today.',
    targetShop: 'A nearby shop', targetContext: 'Your partner makes the stickers by tomorrow.',
    targetMachines: [{ id: 'nearby-printer', kind: 'vinyl', state: 'ready', allocation: 200 }],
  },
  {
    id: 'wide', tab: 'A bigger job', icon: 'size-icon', orderIcon: 'event-backdrop',
    product: 'a 10-foot-wide backdrop', destination: 'Austin', deadline: 'Saturday',
    quantity: 1, unit: 'backdrop', direction: 'outgoing',
    sourceShop: 'Your shop', sourceContext: 'Your 54-inch printer is too narrow.',
    sourceMachines: smallShop({ state: 'unsuited', note: 'Too narrow' }),
    outputContext: 'OUTPUT finds a wider printer.',
    targetShop: 'A partner shop', targetContext: 'Your partner makes the seamless backdrop.',
    targetMachines: [{ id: 'superwide', kind: 'superwide', state: 'ready', allocation: 1 }],
  },
  {
    id: 'local', tab: 'A distant delivery', icon: 'delivery-icon', orderIcon: 'event-stickers',
    product: '200 event stickers', destination: 'Los Angeles', deadline: 'Friday',
    quantity: 200, unit: 'stickers', direction: 'outgoing',
    sourceShop: 'Your shop · Austin', sourceContext: 'Your customer’s event is across the country.',
    sourceMachines: smallShop({ state: 'ready', note: 'Available here' }),
    outputContext: 'OUTPUT finds a printer near the event.',
    targetShop: 'A shop · Los Angeles', targetContext: 'The LA shop makes and delivers the stickers.',
    targetMachines: [{ id: 'la-printer', kind: 'vinyl', state: 'ready', allocation: 200 }],
  },
  {
    id: 'capacity', tab: 'Your spare capacity', icon: 'earn-icon', orderIcon: 'vinyl-stickers',
    product: '300 vinyl stickers', destination: 'Austin', deadline: 'tomorrow',
    quantity: 300, unit: 'stickers', direction: 'incoming',
    sourceShop: 'Another print shop', sourceContext: 'The other shop’s printer is booked.',
    sourceMachines: [{ id: 'busy-printer', kind: 'vinyl', state: 'busy', note: 'Booked 2 days' }],
    outputContext: 'OUTPUT matches their job to your open time.',
    targetShop: 'Your shop', targetContext: 'You fill your idle time with paid work.',
    targetMachines: smallShop({ state: 'ready', note: 'Idle', allocation: 300 }),
  },
  {
    id: 'small', tab: 'A smaller run', icon: 'cards-icon', orderIcon: 'cards-icon',
    product: '100 business cards', destination: 'Austin', deadline: 'Friday',
    quantity: 100, unit: 'business cards', direction: 'outgoing',
    sourceShop: 'Your shop', sourceContext: 'You design the cards and need a print partner.',
    sourceMachines: [{ id: 'design-desk', kind: 'design', state: 'ready', note: 'Artwork ready' }],
    outputContext: 'OUTPUT finds a digital press in Austin.',
    targetShop: 'A partner shop · Austin', targetContext: 'Your partner prints and trims the cards.',
    targetMachines: [{ id: 'digital-press', kind: 'sheetfed', state: 'ready', allocation: 100 }],
  },
  {
    id: 'merch', tab: 'A merch order', icon: 'tshirts', orderIcon: 'tshirts',
    product: '100 printed T-shirts', destination: 'Austin', deadline: 'Friday',
    quantity: 100, unit: 'T-shirts', direction: 'outgoing',
    sourceShop: 'Your shop', sourceContext: 'You have the design, but no T-shirt press.',
    sourceMachines: smallShop({ state: 'unsuited', note: 'Vinyl only' }),
    outputContext: 'OUTPUT finds a shop that prints T-shirts.',
    targetShop: 'A screen-print shop', targetContext: 'Your partner prints the shirts. You keep the customer.',
    targetMachines: [{ id: 'shirt-press', kind: 'screenpress', state: 'ready', allocation: 100 }],
  },
];

// Three fixed messages: source 5.2s, OUTPUT 5.5s, destination 8.2s.
// Equipment still progresses through send, match, accept, produce and complete.
export const storyDurations = [5200, 2500, 3000, 1000, 2200, 5000] as const;
export type StoryPhase = 0 | 1 | 2 | 3 | 4 | 5;
export type StoryFrame = { example: number; phase: StoryPhase; cycle: number };
export function nextStoryFrame(frame: StoryFrame): StoryFrame {
  return frame.phase === 5
    ? { example: (frame.example + 1) % demoJobs.length, phase: 0, cycle: frame.cycle + 1 }
    : { ...frame, phase: (frame.phase + 1) as StoryPhase };
}
export function storyBubbles(job: DemoJob, phase: StoryPhase) {
  return {
    source: job.sourceContext,
    output: job.outputContext,
    target: job.targetContext,
    active: phase < 1 ? 'source' : phase < 3 ? 'output' : 'target',
  } as const;
}
export function machineAsset(machine: FleetMachine) {
  if (machine.kind === 'screenpress') return '/illustrations/print-v3/screenpress.png';
  const name = machine.kind === 'cutter' ? 'flatbed' : machine.kind === 'design' ? 'design-station' : machine.kind;
  return `/pixel/dialup/${name}.png`;
}
export function allocatedMachines(job: DemoJob) { return job.targetMachines.filter(machine => (machine.allocation ?? 0) > 0); }
