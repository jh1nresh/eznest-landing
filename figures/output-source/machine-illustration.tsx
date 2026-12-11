"use client";

import { useId } from 'react';
import type { FleetMachine } from './landing-demo';
// Static export uses the original class names instead of Next.js CSS modules.
const styles = new Proxy({}, {get: (_, key) => String(key)}) as Record<string, string>;

const art = '/illustrations/print-v2/';
const assets: Record<FleetMachine['kind'], string> = {
  vinyl: 'printer', superwide: 'printer', laminator: 'laminator', cutter: 'cutter', sheetfed: 'press', design: 'computer', screenpress: 'screenpress',
};

/** The drawing stays still; only its material and mechanical parts move. */
export function MachineIllustration({ kind, working, running, className = '' }: {
  kind: FleetMachine['kind']; working: boolean; running: boolean; className?: string;
}) {
  const id = useId().replace(/:/g, '');
  const src = (kind === 'screenpress' ? '/illustrations/print-v3/' : art) + assets[kind] + '.png';
  const print = kind === 'vinyl' || kind === 'superwide';
  return <svg className={`${styles.machine} ${className}`} viewBox="0 0 1000 1000" aria-hidden="true" focusable="false"
    data-kind={kind} data-working={working} data-running={running}>
    <defs>
      <clipPath id={`${id}-sheet`}><path d={print ? 'M252 440 L704 475 L668 643 L173 596 Z' : 'M284 444 L738 484 L654 662 L188 609 Z'} /></clipPath>
      <clipPath id={`${id}-roller`}><path d="M226 277 L780 322 L775 445 L211 402 Q184 350 226 277Z" /></clipPath>
      <clipPath id={`${id}-head`}><path d="M516 297 Q538 266 573 278 L645 281 L640 377 L579 397 L563 437 L539 432 L530 397 L513 385Z" /></clipPath>
      <clipPath id={`${id}-squeegee`}><path d="M446 240L741 268L736 350L421 319Z" /></clipPath>
      <mask id={`${id}-body`} maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000">
        <path fill="white" d="M0 0H1000V1000H0Z" />
        {kind === 'cutter' && working && <path fill="black" d="M516 297 Q538 266 573 278 L647 279 L643 382 L580 402 L566 440 L535 438 L526 402 L510 385Z" />}
        {kind === 'screenpress' && working && <path fill="black" d="M446 240L741 268L736 350L421 319Z" />}
      </mask>
    </defs>
    {kind === 'cutter' && working && <g stroke="#182136" strokeWidth="10" strokeLinejoin="round">
      <path fill="#fff" stroke="none" d="M505 367L653 382V449H505Z" />
      <path fill="#fff" d="M500 290L659 300L659 399L501 388Z" />
      <path d="M500 324L660 334M500 363L660 373" strokeWidth="22" />
    </g>}
    {kind === 'screenpress' && working && <path d="M445 237L743 266L738 352L420 322Z" fill="#fffdf7" />}
    <image href={src} width="1000" height="1000" mask={`url(#${id}-body)`} />
    {kind === 'screenpress' && working && <g className={styles.squeegee}><image href={src} width="1000" height="1000" clipPath={`url(#${id}-squeegee)`} /></g>}
    {working && (print || kind === 'laminator') && <g clipPath={`url(#${id}-sheet)`}>
      <path fill={print ? '#fbf9f0' : '#fffef8'} d="M140 430H750V690H140Z" />
      <g className={styles.paper} fill="none" stroke={print ? '#28704b' : '#b58d30'} strokeWidth="10">
        {[-190, 0, 190].map(y => <g key={y} transform={`translate(0 ${y})`}>
          <path d="M269 488c-66 33-61 99-1 100 66 5 95-87 48-104-16-7-33-3-47 4Z" />
          <path d="M427 501c-65 33-60 99 0 100 66 5 95-87 48-104-16-7-33-3-48 4Z" />
          <path d="M586 514c-65 33-60 99 0 100 66 5 95-87 48-104-16-7-33-3-48 4Z" />
        </g>)}
      </g>
      {kind === 'laminator' && <path className={styles.film} d="M120 470L775 520L765 554L110 504Z" fill="white" fillOpacity=".8" />}
    </g>}
    {working && kind === 'laminator' && <g clipPath={`url(#${id}-roller)`}>
      <path className={styles.roller} d="M205 300L791 348M205 420L791 468" fill="none" stroke="#725822" strokeWidth="7" opacity=".55" />
    </g>}
    {working && kind === 'cutter' && <g className={styles.cutterHead}>
      <image href={src} width="1000" height="1000" clipPath={`url(#${id}-head)`} />
    </g>}
    {working && kind === 'sheetfed' && <g className={styles.pressCard}>
      <path d="M798 506L903 509L940 550L835 549Z" fill="#fff" stroke="#182136" strokeWidth="6" strokeLinejoin="round" />
      <path d="M836 519L890 523M847 534L906 537" stroke="#28704b" strokeWidth="6" />
    </g>}
  </svg>;
}

/** Receipt is driven by the illustrated story or a confirmed job status. */
export function ComputerIllustration({ received = false, cycle = false, running = true, delayed = false }: {
  received?: boolean; cycle?: boolean; running?: boolean; delayed?: boolean;
}) {
  return <svg className={styles.computer} viewBox="0 0 1000 1000" aria-hidden="true" focusable="false"
    data-received={received} data-cycle={cycle} data-running={running} data-delayed={delayed}>
    <image href={art + 'computer.png'} width="1000" height="1000" />
    <path className={styles.screen} d="M314 222Q467 223 650 252L643 493Q468 497 313 465Q301 347 314 222Z" fill="#53c27b" />
  </svg>;
}
