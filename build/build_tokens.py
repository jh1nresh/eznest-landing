#!/usr/bin/env python3
"""Builds ../tokens/tokens.json and ../tokens/tokens.css (EZNest landing, DESIGN 2026-10-27).
Every token carries `source`: 
  live          = read from the live CSS/computed styles captured 2026-10-27 14:29 CST (raw/)
  live-computed = computed style at the stated viewport (raw/computed.json)
  adopted       = founder-accepted on 2026-10-26 (see ../../2026-10-26-output-style-from-nestify/tokens.json)
  inferred      = DESIGN extrapolation; NOT on output.jeezlabs.io; needs founder/Eng confirmation
  engine        = value taken from the Colorfigures engine (vendor/colorfigures/core.js)
"""
import json, os
OUT = os.path.join(os.path.dirname(__file__), '..', 'tokens')
G  = 'raw/6715976cdc8de9b0.css'   # landing/page CSS (hashed file name)
GL = 'raw/2ee7faca9a351001.css'   # global CSS (:root, .output-primary)
CJ = 'raw/computed.json'
def T(v, src, cite=None, desc=None, typ=None):
    d = {'$value': v, '$extensions': {'source': src}}
    if typ: d['$type'] = typ
    if cite: d['$extensions']['cite'] = cite
    if desc: d['$description'] = desc
    return d
C = lambda v, src, cite=None, desc=None: T(v, src, cite, desc, 'color')

tok = {'$schema': 'https://design-tokens.github.io/community-group/format/',
 '$description': ('EZNest landing tokens (DESIGN, 2026-10-27). Reuses the OUTPUT style (output.jeezlabs.io, live CSS re-captured 2026-10-27 14:29 CST; '
                  'file hashes identical to the 2026-10-26 audit). `source` per token: live | live-computed | adopted | inferred | engine. DRAFT, not approved.'),
}
# ---------------- colour ----------------
root = GL + ' :root'
tok['color'] = {
 'ink':   C('#182136','live',root,'text, headings, figure ink'),
 'muted': C('#5C6870','live',root,'secondary text, captions'),
 'paper': C('#FFFFFF','live',root,'page'),
 'wash':  C('#F7F7F2','live',root,'section container / figure stage background'),
 'line':  C('#DCE1DD','live',root,'1px hairline (decorative only, 1.32:1)'),
 'line-strong': C('#7C878E','adopted','2026-10-26 tokens.json (founder 15:26)','input / secondary-button border, >=3:1'),
 'body':  C('#3E4855','live',G+' .landing_* body copy (hard-coded)','paragraph text on landing'),
 'blue': {'base': C('#006CF5','live',root,'action, links, focus, kickers, hero payoff'),
          'hover': C('#0054C2','live',root,'button hover; also small blue text on wash (adopted as blue-text)'),
          'shadow': C('#003B8A','live',root,'darkest blue; figure dark tone'),
          'wash': C('#EDF4FF','live',root,'selected/hover row, key-line tint')},
 'green': {'base': C('#28704B','live',root,'OUTPUT only. NOT used on the EZNest tool UI or landing money-free copy'),
           'wash': C('#EDF6EF','live',root,'OUTPUT chip bg (not used here)')},
 'sand': C('#E9E6DD','live',G+' sentence chips (hard-coded)','chip bg'),
 'amber': {'dot': C('#C19753','live',G+' .machine dot (hard-coded)','figure part colour "ochre"'),
           'text-sm': C('#865613','live',G+' pilot-badge (hard-coded)','"Working/Preview" chip text')},
 'sage': C('#91AAA0','live',G+' idle dot (hard-coded)','figure part colour "sage"'),
 'error': {'base': C('#963E35','live',G),'wash': C('#FBEFED','live',G)},
}
# ---------------- Colorfigures figure palette ----------------
ENG = 'vendor/colorfigures/core.js'
tok['figure'] = {
 '$description': ('Colorfigures engine (April Zhu, MIT) re-coloured with OUTPUT tokens. The engine draws 3 flat tone bands (l = lit, m = mid, d = shade), '
                  'a heavy silhouette ink, a flat cast shadow, and a wobble. Engine defaults on the left; the EZNest values replace them via string substitution on the scene (core.js is NOT edited).'),
 'ink':    C('#182136','live',root+' --output-ink  (engine default #231e16 in '+ENG+' const INK)','silhouette + inner ink'),
 'stage':  C('#F7F7F2','live',root+' --output-wash (engine default paper #f2efe7 in CORE_CSS)','figure background; grain texture removed'),
 'shadow': C('#DCE1DD','live',root+' --output-line (engine default #41538f const SHADOW)','flat cast shadow; flat cool grey replaces the engine blue'),
 'palette': {
   'output': {'l': C('#006CF5','live',root+' blue'), 'm': C('#0054C2','live',root+' blue-hover'), 'd': C('#003B8A','live',root+' blue-shadow'),
              '$description': 'object body (machine, folder). Registered as PALS.output in the figure page; the engine colour swatches are hidden in embed mode.'},
   'sheet':  {'l': C('#FFFFFF','live',root+' paper'), 'm': C('#F7F7F2','live',root+' wash'), 'd': C('#DCE1DD','live',root+' line'), '$description': 'roll / sheet material'},
   'part-blue':  {'l': C('#006CF5','live',root+' blue'), 'm': C('#0054C2','live',root+' blue-hover'), 'd': C('#003B8A','live',root+' blue-shadow')},
   'part-ochre': {'l': C('#C19753','live',G+' dot'), 'm': C('#A27F46','inferred','engine mix(l,#000,.16)'), 'd': C('#705830','inferred','engine mix(l,#000,.42)')},
   'part-sage':  {'l': C('#91AAA0','live',G+' dot'), 'm': C('#7A8F86','inferred','engine mix(l,#000,.16)'), 'd': C('#54635D','inferred','engine mix(l,#000,.42)')},
   'part-slate': {'l': C('#5C6870','live',root+' muted'), 'm': C('#4D575E','inferred','engine mix(l,#000,.16)'), 'd': C('#353C41','inferred','engine mix(l,#000,.42)')}},
 'cut-line': C('#006CF5','live',root+' blue','dashed contour in the "Cut lines" scene'),
 'label-pill': {'bg': C('#FFFFFF','live',root+' paper (engine #fff4d6)'), 'bg-on': C('#EDF4FF','live',root+' blue-wash (engine --accent)'), 'ink': C('#182136','live',root+' ink')},
 'wobble': T('2.4','engine',ENG+' filter#hand feDisplacementMap scale (slider default)','hand-drawn displacement; 0 = clean. Keep 2.4 on the landing (it is the Colorfigures signature).'),
 'ink-weight': T({'silhouette': 2.6, 'inner': 1.0, 'unit': 'model units, auto-scaled by the engine INK_K'},'engine',ENG+' hullInk / ink()'),
}
# ---------------- type ----------------
fam = "'OUTPUT Shop', Arial, sans-serif"
tok['font'] = {
 'family': {'sans': T([ 'OUTPUT Shop','Arial','sans-serif'],'live',GL+' font stack; Archivo variable 100-900 self-hosted'),
            'mono': T(['ui-monospace','SFMono-Regular','Menlo','monospace'],'live',G+' code / facts'),
            'figure-label': T(['ui-monospace','SFMono-Regular','Menlo','monospace'],'engine',ENG+' tx()/tag()','on-object LCD text only; all other figure text is OUTPUT Shop')},
 'license': T('Archivo is SIL OFL 1.1 (Omnibus-Type). The site serves it as "OUTPUT Shop"; the file is copied from the 2026-10-26 audit assets.','inferred','../2026-10-26-output-style-from-nestify/assets/Archivo.ttf')}
def ty(role, d1440, d390, rule, src='live-computed', cite=None):
    return {'desktop': d1440, 'mobile': d390, 'rule': rule, '$extensions': {'source': src, 'cite': cite or CJ}}
tok['type'] = {
 '$description': 'role -> size/line-height/weight/letter-spacing. desktop = 1440 viewport, mobile = 390 viewport (computed). `rule` = the clamp() found in the CSS.',
 'display':  ty('h1',  {'size':'136px','lh':'133.28px','wt':800,'ls':'-8.976px (-0.066em)'}, {'size':'60.45px','lh':'59.24px','wt':800,'ls':'-3.99px'},
                'clamp(64px,10vw,136px); <=1120: clamp(64px,10.5vw,84px); <=520: clamp(50px,15.5vw,72px)', cite=G+' .landing_hero h1; '+CJ+' h1'),
 'display-md': ty('inferred',{'size':'84px','lh':'.98','wt':800,'ls':'-.066em'},{'size':'50px','lh':'.98','wt':800,'ls':'-.066em'},
                'EZNest hero is longer than "OUTPUT"; use the <=1120 value from 1440 down. Same CSS rules as display.', src='inferred', cite=G+' .landing_hero h1 @media(max-width:1120px)'),
 'h2-xl': ty('payH2',{'size':'56px','lh':'59.36px','wt':750,'ls':'-2.8px'},{'size':'32px','lh':'33.92px','wt':750,'ls':'-1.6px'},'clamp(34px,4.5vw,56px)',cite=CJ+' payH2'),
 'h2-lg': ty('valueH2',{'size':'54px','lh':'58.32px','wt':650,'ls':'-2px'},{'size':'36px','lh':'38.88px','wt':650,'ls':'-2px'},'clamp(38px,4vw,54px)',cite=G+' .landing_valueHeading h2'),
 'h2-md': ty('closingH2',{'size':'46px','lh':'50.6px','wt':650,'ls':'-1.5px'},{'size':'30px','lh':'33px','wt':650,'ls':'-1.5px'},'clamp(30px,3.3vw,46px)',cite=G+' .landing_closingCta h2'),
 'h2':    ty('h2',{'size':'29px','lh':'34.8px','wt':650,'ls':'-1.16px'},{'size':'25px','lh':'30px','wt':650,'ls':'-1px'},'29px / 25px <=650'),
 'h3-lg': ty('sendBenefitH3',{'size':'25px','lh':'28.75px','wt':650,'ls':'-0.7px'},{'size':'20px','lh':'23px','wt':650,'ls':'-0.7px'},'25px / 20px'),
 'h3':    ty('payLiH3',{'size':'17px','lh':'22.1px','wt':650,'ls':'-0.425px'},{'size':'14px','lh':'18.2px','wt':650,'ls':'-0.35px'},'17px / 14px'),
 'lead':  ty('heroP',{'size':'17px','lh':'28.9px','wt':400,'ls':'normal'},{'size':'14px','lh':'23.8px','wt':400,'ls':'normal'},'17px/1.7; 14px <=520; colour muted'),
 'body':  ty('body',{'size':'15px','lh':'22.5px','wt':400,'ls':'normal'},{'size':'15px','lh':'22.5px','wt':400,'ls':'normal'},'15px/1.5'),
 'small': ty('payLiP',{'size':'12px','lh':'19.2px','wt':400,'ls':'normal'},{'size':'12px','lh':'19.2px','wt':400,'ls':'normal'},'12px/1.6'),
 'button':ty('primaryBtn',{'size':'13px','lh':'19.5px','wt':600,'ls':'normal'},{'size':'13px','lh':'19.5px','wt':600,'ls':'normal'},'600 13px/1.5'),
 'kicker':ty('valueNum',{'size':'11px','lh':'normal','wt':400,'ls':'1px','transform':'uppercase (inferred)'},{'size':'11px','lh':'normal','wt':400,'ls':'1px'},'11px, +1px tracking, blue. Use blue.hover on wash (adopted contrast fix).'),
 'caption': ty('illNote',{'size':'10px','lh':'17px','wt':400,'ls':'normal'},{'size':'10px','lh':'17px','wt':400,'ls':'normal'},'10px/1.7 muted; EZNest uses 11px min for the "illustration" caption (inferred, readability)'),
 'brand': ty('brand',{'size':'25px','lh':'26.25px','wt':800,'ls':'-1px'},{'size':'23px','lh':'24.15px','wt':800,'ls':'-1px'},'wordmark; sub-tag 8px/1.6px tracking muted (.landing_brand small)'),
}
# ---------------- space / radius / border / shadow ----------------
tok['space'] = {
 '$description': 'The site has no spacing scale. Observed values + the 4-based scale Eng should use (inferred).',
 'scale': T(['4','8','12','16','20','24','32','40','48','56','64','76','90'],'inferred','observed set in raw CSS: 4,6,8,9,10,12,13,14,16,18,20,22,24,28,32,36,40,48,56,60,76,90'),
 'section-gap': T('76px','live',G+' .landing_value margin-top (live-computed value card)'),
 'content-pad-x': T({'desktop':'40px','tablet':'24px','mobile':'17-20px'},'live-computed',G+' .landing_footer margin 0 40px / 0 24px; header 22px 20px at 390'),
 'hero-pad': T({'desktop':'65px 0 76px','mobile':'40px 0 50px'},'live-computed',CJ+' hero'),
}
tok['radius'] = {'badge': T('5px','live',G),'chip':T('6px','live-computed',CJ+' mark'),'input':T('8px','live',G),'button':T('8px','live',GL+' .output-primary'),
  'card':T('14px','live',G),'figure-frame':T('24px','inferred','same as section container; matches colorfigures soft frame'),'section':T({'desktop':'24px','mobile':'20px'},'live-computed',CJ+' value'),'pill':T('999px','engine',ENG+' .act (action pill buttons)'),
  'pixel':T('0','live','square pixel motif, e.g. 8px blue squares')}
tok['border'] = {'hairline':T('1px solid {color.line}','live',G+' .landing_footer border-top'),'focus':T('3px solid {color.blue.base}; offset 3px','live','2026-10-26 tokens.css :focus-visible'),
  'strong':T('1px solid {color.line-strong}','adopted'),'figure-ink':T('1.2px solid {figure.ink}','engine',ENG+' #fig ink')}
tok['shadow'] = {'none':T('none','live','landing is flat'),'hard':T('3px 3px 0 {color.ink}','live','app dialect only (tool UI); NOT on the marketing landing, except figure toast/chips (engine)'),
  'popover':T('0 20px 80px #18213626','live','2026-10-26 audit')}
# ---------------- layout / breakpoints ----------------
tok['breakpoint'] = {'$description':'max-width media queries found in raw/6715976cdc8de9b0.css (counts in README). Design to 3 layouts.',
  'desktop-wide':T('1121px+','live',G+' @media(max-width:1120px)'),'desktop':T('800-1120px','live'),'tablet':T('651-799px','live',G+' @media(max-width:799px)'),'mobile':T('<=650px','live',G+' @media(max-width:650px) x7'),
  'small':T('<=520px','live',G+' @media(max-width:520px); 480/440/420/400/360 also present'),'all':T(['1120','799','650','520','500','480','440','420','400','360'],'live'),
  'review-viewports':T(['1440','390'],'inferred','requested screenshot sizes')}
tok['layout'] = {'content':T('1200px','live-computed',CJ+' hero width'),'header-max':T('1320px','live-computed',CJ+' header'),'closing-max':T('1280px','live-computed',CJ+' closingCta'),
  'text-measure':T('580px','live-computed',CJ+' heroP max-width'),'header-h':T({'desktop':'90px','mobile':'81px'},'live-computed',CJ+' header'),
  'figure-aspect':T('4 / 3 (desktop) · 3 / 4 (mobile variant)','inferred','engine viewBox is 4:3; mobile uses a taller frame + a stacked button row'),
  'touch-target-min':T('44px','inferred','WCAG 2.5.5 / HoP Q-2; live primary button is 45.5px tall')}
# ---------------- motion ----------------
tok['motion'] = {
 '$description':'OUTPUT motion = stepped pixel motion + one expo-out ease. The EZNest figure keeps both: hand-drawn bodies ease, the counter/pixel motif steps.',
 'ease': {'expo-out':T('cubic-bezier(.16,1,.3,1)','live',G+' landing_exchangeEarn 6s'),'out':T('ease-out','live',G+' companion reveal .12s / detailSwap .3s'),
          'in-out':T('ease-in-out','live',G+' machine-illustration cutPass 3.6s alternate'),'linear':T('linear','live',G+' roller / film loops'),
          'steps-4':T('steps(4)','live',G+' fileArrives .35s'),'steps-8':T('steps(8)','live',G+' exchangeFile 6s'),'steps-12':T('steps(12)','live',G+' matching send 1.5s'),'step-end':T('step-end','live',G+' dialup .9s')},
 'duration': {'instant':T('120ms','live',G+' companion panel reveal'),'fast':T('150ms','live','2026-10-26 audit: hover color/background'),'base':T('280ms','live',G+' contextBubble opacity'),
              'swap':T('300-450ms','live',G+' detailSwap'),'arrive':T('350ms','live',G+' fileArrives steps(4)'),'loop-dots':T('900ms','live',G+' dialup'),'loop-send':T('1500ms','live',G+' matching send steps(12)'),'loop-long':T('6000ms','live',G+' exchange')},
 'figure': {'$description':'EZNest nesting figure timings (proposal; see nesting-animation-script.md). Seconds.',
   'scene-parts':T(1.0,'inferred','figures/src/nesting.js EZ_T'),'scene-row':T(3.4,'inferred','EZ_E[1]=4.4'),'scene-nest':T(3.7,'inferred','EZ_E[2]=8.1'),'scene-cut':T(2.0,'inferred','EZ_E[3]=10.1'),'scene-folder':T(2.2,'inferred','12.3'),'scene-bridge':T(1.3,'inferred','EZ_E[4]=13.6'),
   'part-hop':T(0.62,'inferred','hop arc, expo-out (row); .9s nest'),'part-stagger':T('0.17 row / 0.12 nest','inferred'),'counter-step':T('10 square blocks follow the length marker (no unit, no %)','inferred','mirrors OUTPUT pixel squares'),
   'total-auto':T(13.6,'inferred','measured fps ~25 at 1x, ~22 at 4x CPU throttle'),'loops':T(2,'inferred','HoP A-3: then rest on final frame + Replay'),'pause-control':T('required (>5s)','inferred','HoP A-3')},
 'reduced-motion':T('no animation: figure shows the final frame of each scene as stills; step buttons switch stills; counter static','inferred','mirrors the live rule *{animation:none!important;transition:none!important} (G @media(prefers-reduced-motion:reduce)) and adds stills')}
# ---------------- components ----------------
tok['component'] = {
 'nav': {'$extensions':{'source':'live-computed','cite':CJ+' header, brand, brandSmall; links/CTA inferred'},
   'height':{'desktop':'90px','mobile':'81px'},'padding':{'desktop':'27px 42px','tablet':'25px 24px','mobile':'22px 20px'},'max-width':'1320px','layout':'flex, align center',
   'brand':{'font':'800 25px/1.05 OUTPUT Shop','ls':'-1px','mobile-size':'23px','sub':'8px, 1.6px tracking, uppercase, muted'},
   'live-site':'only the brand is rendered (no nav links)',
   'inferred':{'links':'13px/600, muted -> ink hover, gap 24px, anchors: How nesting works, OUTPUT, FAQ','cta':'primary button, right aligned','mobile':'brand + CTA only; anchor links hidden (no hamburger needed)','sticky':'no (live is static)'}},
 'button': {
   'primary':{'bg':'{color.blue.base}','bg-hover':'{color.blue.hover}','fg':'#FFFFFF','radius':'8px','padding':'13px 18px','font':'600 13px/1.5','min-height':'45.5px','shadow':'none','disabled':'opacity .5','source':'live','cite':GL+' .output-primary'},
   'secondary':{'bg':'{color.paper}','fg':'{color.ink}','border':'1px solid {color.line-strong}','radius':'8px','padding':'13px 18px','font':'600 13px/1.5','hover-bg':'{color.wash}','source':'inferred','cite':'adopted line-strong; no live equivalent'},
   'quiet':{'fg':'{color.muted}','padding':'8px 0','weight':400,'source':'live','cite':'2026-10-26 audit .quiet-action'},
   'figure-step':{'description':'Colorfigures action pill, restyled','bg':'{color.paper}','fg':'{color.ink}','border':'1.5px solid {color.ink}','radius':'999px','padding':'11px 16px (>=44px tall)','font':'600 13px OUTPUT Shop','disabled':'opacity .35','active-bg':'{color.blue.wash}','source':'engine+inferred','cite':ENG+' .act (padding 5px 14px, mono); enlarged for touch'}},
 'card': {
   'value':{'bg':'{color.wash}','radius':{'desktop':'24px','mobile':'20px'},'padding':{'desktop':'48px 56px 56px','mobile':'28px 20px'},'border':'none','source':'live-computed','cite':CJ+' value'},
   'step':{'bg':'{color.paper}','border':'1px solid {color.line}','radius':'14px','padding':'24px','source':'inferred','cite':'radius.card 14 (live), 1px line border (live footer rule)'},
   'figure-frame':{'bg':'{figure.stage}','border':'1px solid {color.line}','radius':'24px','padding':'0','overflow':'hidden','source':'inferred','cite':'iframe frame: OUTPUT embeds its companion in an iframe too'},
   'fact':{'bg':'{color.blue.wash}','radius':'14px','padding':'20px 24px','source':'inferred'}},
 'chip': {'bg':'{color.sand}','fg':'{color.muted}','radius':'6px','padding':'1px 9px','font':'12px','status-preview':'text {color.amber.text-sm} on amber wash','source':'live-computed','cite':CJ+' mark (6px, padding 1px 9px)'},
 'footer': {'$extensions':{'source':'live-computed','cite':G+' .landing_footer; '+CJ+' footerHTML'},
   'max-width':'1200px','padding':'24px 0 30px','border-top':'1px solid {color.line}','layout':'flex, space-between, wrap, gap 12px 18px','font':'11px {color.muted}','nav-gap':'14px','link-hover':'underline, offset 4px','margin-x':{'desktop':'40px','mobile':'24px'},
   'required-content':'Colorfigures credit + MIT notice (april-zhu.com/colorfigures) on every page that embeds the engine',
   'closing-band':{'max-width':'1280px','padding':{'desktop':'60px 40px 64px','mobile':'40px 20px'},'gap':'48px','h2':'type.h2-md','source':'live-computed'}},
 'faq':{'item-border':'1px solid {color.line}','summary':'17px/650, padding 20px 0, 44px min-height','answer':'15px/1.5 {color.body}','source':'inferred'},
}
json.dump(tok, open(os.path.join(OUT,'tokens.json'),'w'), indent=1, ensure_ascii=False)

# ---------------- CSS ----------------
css = '''/* EZNest landing tokens (DESIGN, 2026-10-27) - mirrors tokens.json. DRAFT, not approved.
   Source of truth: live CSS of https://output.jeezlabs.io captured 2026-10-27 14:29 CST (raw/).  [live] = declared there, [inferred] = DESIGN extrapolation.
   Colorfigures figure palette: engine by April Zhu (MIT) - see vendor/colorfigures/LICENSE and the footer credit rule. */
@font-face{font-family:"OUTPUT Shop";src:url("assets/Archivo.ttf") format("truetype");font-weight:100 900;font-style:normal;font-display:swap}
:root{
  color-scheme:light;
  /* colour [live :root] */
  --output-blue:#006CF5; --output-blue-hover:#0054C2; --output-blue-shadow:#003B8A; --output-blue-wash:#EDF4FF;
  --output-ink:#182136; --output-muted:#5C6870; --output-paper:#FFFFFF; --output-wash:#F7F7F2; --output-line:#DCE1DD;
  --output-ink-soft:#18213612; --output-backdrop:#18213655;
  /* colour [live, hard-coded on site] */
  --output-x-body:#3E4855; --output-x-sand:#E9E6DD; --output-x-amber-dot:#C19753; --output-x-amber-text-sm:#865613; --output-x-dot-idle:#91AAA0;
  --output-x-error:#963E35; --output-x-error-wash:#FBEFED;
  /* colour [adopted 2026-10-26] */
  --output-line-strong:#7C878E; --output-blue-text:#0054C2;
  /* NOT for EZNest: --output-green* (OUTPUT money colour). Left undeclared on purpose. */
  /* figure (Colorfigures re-colour) */
  --fig-ink:#182136; --fig-stage:#F7F7F2; --fig-shadow:#DCE1DD; --fig-cut:#006CF5; --fig-wobble:2.4;
  --fig-body-l:#006CF5; --fig-body-m:#0054C2; --fig-body-d:#003B8A;
  --fig-sheet-l:#FFFFFF; --fig-sheet-m:#F7F7F2; --fig-sheet-d:#DCE1DD;
  --fig-ochre-l:#C19753; --fig-ochre-m:#A27F46; --fig-ochre-d:#705830;   /* m,d inferred */
  --fig-sage-l:#91AAA0;  --fig-sage-m:#7A8F86;  --fig-sage-d:#54635D;    /* m,d inferred */
  --fig-slate-l:#5C6870; --fig-slate-m:#4D575E; --fig-slate-d:#353C41;   /* m,d inferred */
  /* type */
  --font-sans:"OUTPUT Shop",Arial,sans-serif; --font-mono:ui-monospace,SFMono-Regular,Menlo,monospace;
  --fs-display:clamp(50px,15.5vw,72px); --fw-display:800; --lh-display:.98; --ls-display:-.066em;       /* <=520 */
  --fs-h2-xl:clamp(34px,4.5vw,56px); --fw-h2-xl:750; --ls-h2-xl:-.05em;
  --fs-h2-lg:clamp(38px,4vw,54px);   --fw-h2-lg:650; --ls-h2-lg:-2px;   --lh-h2:1.08;
  --fs-h2-md:clamp(30px,3.3vw,46px); --fw-h2-md:650; --ls-h2-md:-1.5px;
  --fs-h2:29px; --fw-h2:650; --ls-h2:-.04em;
  --fs-h3-lg:25px; --fw-h3-lg:650; --ls-h3-lg:-.7px;
  --fs-h3:17px; --fw-h3:650; --ls-h3:-.025em;
  --fs-lead:17px; --lh-lead:1.7; --fs-body:15px; --lh-body:1.5; --fs-small:12px; --lh-small:1.6; --fs-button:13px; --fs-kicker:11px; --ls-kicker:1px; --fs-caption:11px;
  /* space / radius */
  --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px; --sp-5:20px; --sp-6:24px; --sp-8:32px; --sp-10:40px; --sp-12:48px; --sp-14:56px; --sp-16:64px; --sp-19:76px; --sp-22:90px;  /* inferred scale */
  --r-badge:5px; --r-chip:6px; --r-button:8px; --r-card:14px; --r-section:24px; --r-pill:999px;
  --shadow-popover:0 20px 80px #18213626;
  /* layout */
  --w-content:1200px; --w-header:1320px; --w-closing:1280px; --w-measure:580px; --h-header:90px; --pad-x:40px; --gap-section:76px; --touch-min:44px;
  /* motion [live] */
  --ease-expo-out:cubic-bezier(.16,1,.3,1); --ease-out:ease-out; --ease-in-out:ease-in-out; --ease-steps-4:steps(4); --ease-steps-8:steps(8); --ease-steps-12:steps(12);
  --dur-instant:.12s; --dur-fast:.15s; --dur-base:.28s; --dur-swap:.45s; --dur-arrive:.35s; --dur-loop-send:1.5s; --dur-loop-long:6s;
  /* figure timeline [inferred], seconds - see nesting-animation-script.md */
  --t-parts:1s; --t-row:3.4s; --t-nest:3.7s; --t-cut:2s; --t-folder:2.2s; --t-bridge:1.3s; --t-total:13.6s; --t-hop:.62s; --t-stagger:.17s;
}
@media (max-width:1120px){:root{--fs-display:clamp(64px,10.5vw,84px)}}
@media (max-width:799px){:root{--r-section:20px; --pad-x:24px; --h-header:88px}}
@media (max-width:520px){:root{--fs-display:clamp(50px,15.5vw,72px); --fs-lead:14px; --fs-h3:14px; --fs-h3-lg:20px; --pad-x:20px; --h-header:81px}}
@media (prefers-reduced-motion:reduce){*,:after,:before{scroll-behavior:auto!important;animation:none!important;transition:none!important}}
:where(a,button,input,select,textarea,summary):focus-visible{outline:3px solid var(--output-blue);outline-offset:3px}
/* ---------- component specs as classes (reference implementation; layout/ uses these) ---------- */
.ez-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:var(--touch-min);background:var(--output-blue);color:#fff;border:0;border-radius:var(--r-button);padding:13px 18px;font:600 var(--fs-button)/1.5 var(--font-sans);text-decoration:none;cursor:pointer}
.ez-btn:hover{background:var(--output-blue-hover)}
.ez-btn[disabled],.ez-btn[aria-disabled=true]{opacity:.5;cursor:default}
.ez-btn--secondary{background:var(--output-paper);color:var(--output-ink);border:1px solid var(--output-line-strong)}
.ez-btn--secondary:hover{background:var(--output-wash)}
.ez-nav{max-width:var(--w-header);height:var(--h-header);margin:auto;padding:27px 42px;display:flex;align-items:center;gap:24px}
@media (max-width:799px){.ez-nav{padding:25px 24px}} @media (max-width:520px){.ez-nav{padding:22px 20px}}
.ez-card{background:var(--output-wash);border-radius:var(--r-section);padding:48px 56px 56px}
@media (max-width:799px){.ez-card{padding:28px 20px}}
.ez-footer{max-width:var(--w-content);margin:0 var(--pad-x);padding:24px 0 30px;border-top:1px solid var(--output-line);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px 18px;font-size:11px;color:var(--output-muted)}
'''
open(os.path.join(OUT,'tokens.css'),'w').write(css)
print('ok')
