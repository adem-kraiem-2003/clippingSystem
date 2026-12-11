"""Montage « pro » des clips Cancún dans HyperFrames.

Mise en page : titre parlé en haut (Kinetic Type), bande vidéo de 1080x800 (elle coupe les sous-titres incrustés de la
source, lignes 809-909), sous-titres en dessous. Les 16 styles du catalogue de clipper (config/motions.yaml) sont portés
depuis les gabarits src/clipper/motions/*.html, sans animation de tracé SVG (le rendu ne les suit pas : les traits sont
révélés par clip-path). Couch Wall, Green Screen et Frame Break utilisent la vidéo détourée de matte.py, posée dans la même
enveloppe caméra que la vidéo d'origine. Le B-roll vient de la vidéo source de Juvon, son coupé."""
import math
import random
import re
import shutil
import subprocess
from pathlib import Path

import shorts as S
import soft
from house_style import HOUSE_CSS, canvas_layer, topbar_css  # noqa: F401  (canvas_layer réexporté pour les scripts)

FULL_SOURCE = Path(r"C:\Users\Gigabyte\Downloads\Spending $7,000 In Cancun on a random Tuesday.mp4")
VENV_PY = Path(r"D:\clipping-system\.venv\Scripts\python.exe")
BAND_TOP, BAND_H = 520, 800
CAPTION_TOP = 1352
TITLE_TOP = 292
RED = S.KINETIC_RED
CHECK_PATH = '<svg viewBox="0 0 40 40"><path d="M6 21l9 9L34 9"/></svg>'

PRO_CSS = r"""
#band { top: 520px; height: 800px; }
.vignette { background: radial-gradient(ellipse at 50% 42%, transparent 58%, rgba(0,0,0,.38) 100%); }
.cam video { filter: contrast(1.08) saturate(1.06); }
/* titre parlé, en haut */
.ttl { position: absolute; left: 56px; right: 44px; }
.ttl .a { display: block; font: 700 var(--fa, 64px)/1 "UI"; letter-spacing: -.055em; color: #fff;
  animation: kt-in .4s cubic-bezier(.16,1,.3,1) .05s both; }
.ttl .b { display: block; margin-top: 4px; font: italic 700 var(--fb, 94px)/.95 "Serif"; letter-spacing: -.05em; color: #FF3B3B;
  animation: kt-in .45s cubic-bezier(.16,1,.3,1) .22s both; }
/* Headline Wipe */
.hw { position: absolute; left: var(--x, 56px); right: 40px; }
.hw .kick { display: inline-block; margin-bottom: 14px; padding: 8px 16px 6px; border-radius: 8px; font: 700 28px "UI";
  letter-spacing: .08em; text-transform: uppercase; color: #04140a; background: #2BFF6B;
  animation: hw-kick .36s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.hw .line { position: relative; display: table; margin: 0 0 6px; }
.hw .txt { display: block; padding: 0 8px; font: 900 var(--fs, 96px)/1.02 "Black"; letter-spacing: -.03em;
  text-transform: uppercase; color: #fff; -webkit-text-stroke: 8px #000; paint-order: stroke fill; opacity: 0;
  animation: hw-show 1ms linear calc(var(--t) + .24s) forwards; }
.hw .txt em { font-style: normal; color: #2BFF6B; }
.hw .wipe { position: absolute; left: 0; right: 0; top: 6%; bottom: 6%; background: #2BFF6B; transform: scaleX(0);
  transform-origin: left center; animation: hw-in .24s cubic-bezier(.77,0,.175,1) var(--t) both,
  hw-out .3s cubic-bezier(.77,0,.175,1) calc(var(--t) + .24s) forwards; }
@keyframes hw-in { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes hw-out { from { transform-origin: right center; transform: scaleX(1); } to { transform-origin: right center; transform: scaleX(0); } }
@keyframes hw-show { to { opacity: 1; } }
@keyframes hw-kick { from { opacity: 0; transform: scale(.6); } to { opacity: 1; transform: none; } }
/* Glass Type */
.gl { position: absolute; left: 50px; right: 50px; padding: 26px 40px 34px; border-radius: 34px; overflow: hidden;
  background: linear-gradient(150deg, rgba(18,18,22,.62), rgba(18,18,22,.38)); border: 2px solid rgba(255,255,255,.26);
  box-shadow: 0 30px 70px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.5);
  -webkit-backdrop-filter: blur(26px) saturate(150%); backdrop-filter: blur(26px) saturate(150%);
  animation: gl-in .52s cubic-bezier(.16,1,.3,1) 0s both; }
.gl .sheen { position: absolute; top: -40%; bottom: -40%; left: -30%; width: 22%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.35), transparent); transform: translateX(-120%) rotate(18deg);
  animation: gl-sheen 1.1s cubic-bezier(.77,0,.175,1) .36s both; }
.gl .k { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; font: 700 26px "UI"; letter-spacing: .12em;
  text-transform: uppercase; color: rgba(255,255,255,.85); }
.gl .k i { width: 16px; height: 16px; border-radius: 50%; background: #2BFF6B; box-shadow: 0 0 18px #2BFF6B; }
.gl .tx { font: 700 var(--fs, 70px)/1.1 "UI"; letter-spacing: -.045em; color: #fff; text-shadow: 0 3px 18px rgba(0,0,0,.35); }
.gl .w { display: inline-block; margin-right: .22em; animation: gl-word .42s cubic-bezier(.23,1,.32,1) var(--t) both; }
.gl .w.hl { color: #2BFF6B; }
@keyframes gl-in { from { opacity: 0; transform: translateY(30px) scale(.96); filter: blur(14px); } to { opacity: 1; transform: none; filter: blur(0); } }
@keyframes gl-sheen { from { transform: translateX(-120%) rotate(18deg); } to { transform: translateX(620%) rotate(18deg); } }
@keyframes gl-word { from { opacity: 0; transform: translateY(18px); filter: blur(10px); } to { opacity: 1; transform: none; filter: blur(0); } }
/* Checklist */
.ck { position: absolute; padding: 24px 38px 16px; border-radius: 30px; background: linear-gradient(160deg, #f8f4ec, #eae1d0);
  box-shadow: 0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.8); animation: ck-card .42s cubic-bezier(.23,1,.32,1) 0s both; }
.ck .hd { display: flex; align-items: center; gap: 14px; margin-bottom: 4px; font: 900 26px "Black"; letter-spacing: .06em;
  text-transform: uppercase; color: rgba(0,0,0,.5); }
.ck .hd i { width: 48px; height: 8px; border-radius: 4px; background: #2BFF6B; }
.ck .row { display: flex; align-items: center; gap: 22px; padding: 12px 0; border-top: 2px solid rgba(0,0,0,.08);
  animation: ck-rise .46s cubic-bezier(.23,1,.32,1) var(--t) both; }
.ck .row.first { border-top: 0; }
.ck .box { position: relative; flex: none; width: 58px; height: 58px; box-sizing: border-box; border-radius: 15px;
  border: 5px solid rgba(19,19,19,.4); }
.ck .fill { position: absolute; inset: -5px; border-radius: 15px; background: #2BFF6B; box-shadow: 0 0 26px rgba(43,255,107,.6);
  transform: scale(0); animation: ck-pop .38s cubic-bezier(.34,1.56,.64,1) var(--c) forwards; }
.ck .mk { position: absolute; left: 4px; top: 4px; width: 40px; height: 40px; clip-path: inset(-10px 100% -10px -10px);
  animation: reveal .3s cubic-bezier(.23,1,.32,1) calc(var(--c) + .09s) forwards; }
.ck .mk svg { width: 100%; height: 100%; overflow: visible; }
.ck .mk path { fill: none; stroke: #04130a; stroke-width: 7; stroke-linecap: round; stroke-linejoin: round; }
.ck .lb { font: 900 var(--fs, 50px)/1.05 "Black"; letter-spacing: -.02em; text-transform: uppercase; color: #131313; }
@keyframes ck-card { from { opacity: 0; transform: translateY(-24px) scale(.96); } to { opacity: 1; transform: none; } }
@keyframes ck-rise { from { opacity: 0; transform: translateY(22px); filter: blur(8px); } to { opacity: 1; transform: none; filter: blur(0); } }
@keyframes ck-pop { from { transform: scale(0); } to { transform: scale(1); } }
/* Chart Grow */
.cg { position: absolute; padding: 22px 34px 12px; border-radius: 30px;
  background: linear-gradient(160deg, rgba(24,30,40,.92), rgba(8,11,16,.86)); border: 2px solid rgba(255,255,255,.1);
  box-shadow: 0 30px 80px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.08); animation: ck-card .42s cubic-bezier(.23,1,.32,1) 0s both; }
.cg .ct { font: 900 28px "Black"; letter-spacing: .04em; text-transform: uppercase; color: rgba(255,255,255,.7); }
.cg .plot { position: relative; height: var(--ph, 330px); margin-top: 8px; display: flex; align-items: flex-end; justify-content: center;
  gap: 46px; border-bottom: 4px solid rgba(255,255,255,.2); }
.cg .grid { position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(255,255,255,.07) 0 2px, transparent 2px 66px); }
.cg .col { position: relative; width: var(--bw, 150px); height: 100%; }
.cg .bar { position: absolute; left: 0; right: 0; bottom: 0; height: var(--h); border-radius: 14px 14px 5px 5px;
  background: linear-gradient(180deg, #2BFF6B, #0f9d3e); box-shadow: 0 0 40px rgba(43,255,107,.5); transform-origin: 50% 100%;
  transform: scaleY(0); animation: cg-grow .82s cubic-bezier(.16,1,.3,1) var(--t) forwards; }
.cg .val { position: absolute; left: -160px; right: -160px; bottom: calc(var(--h) + 12px); text-align: center; white-space: nowrap;
  font: 900 var(--vs, 72px)/1 "Black"; color: #fff; opacity: 0; animation: fade-in .2s ease var(--t) forwards; }
.cg .lbl { position: absolute; left: -80px; right: -80px; top: calc(100% + 10px); text-align: center; font: 700 30px "UI";
  text-transform: uppercase; color: rgba(255,255,255,.78); }
.cg .foot { height: 52px; }
.dig { display: inline-block; height: 1em; overflow: hidden; vertical-align: top; }
.dig .c { display: flex; flex-direction: column; animation: tick-roll .9s cubic-bezier(.16,1,.3,1) var(--t) both; }
.dig .c span { display: block; height: 1em; line-height: 1em; }
@keyframes cg-grow { from { transform: scaleY(0); } to { transform: scaleY(1); } }
/* Doodle Boil */
.dd { position: absolute; left: 0; top: 0; width: 1080px; height: 800px; clip-path: inset(-60px 100% -60px -60px);
  animation: reveal var(--dur, .5s) cubic-bezier(.23,1,.32,1) var(--t) forwards; }
.dd svg { width: 100%; height: 100%; overflow: visible; animation: boil .36s steps(1) var(--t) 40; }
.dd path { fill: none; stroke: var(--c, #fff); stroke-width: 12; stroke-linecap: round; stroke-linejoin: round;
  filter: drop-shadow(0 5px 0 rgba(0,0,0,.45)); }
.ddl { position: absolute; transform: translate(-50%,-50%) rotate(-6deg); font: 700 var(--fs, 64px) "Hand"; color: var(--c, #fff);
  white-space: nowrap; text-shadow: 0 5px 0 rgba(0,0,0,.5), 0 0 3px #000; animation: dd-lab .36s cubic-bezier(.34,1.56,.64,1) var(--t) both; }
@keyframes boil { 0% { transform: translate(0,0) rotate(0); } 33% { transform: translate(1.5px,-1px) rotate(.35deg); }
  66% { transform: translate(-1px,1.5px) rotate(-.3deg); } }
@keyframes dd-lab { from { opacity: 0; transform: translate(-50%,-50%) rotate(-6deg) scale(.5); } to { opacity: 1; transform: translate(-50%,-50%) rotate(-6deg) scale(1); } }
/* Phone Mockup */
.ph { position: absolute; top: 30px; width: 420px; height: 860px; transform: scale(.82); }
.ph.right { right: 40px; transform-origin: top right; } .ph.left { left: 40px; transform-origin: top left; }
.ph .wrap { position: absolute; inset: 0; transform-origin: 50% 100%; animation: ph-in .68s cubic-bezier(.16,1,.3,1) 0s both; }
.ph .body { position: absolute; inset: 0; box-sizing: border-box; padding: 14px; border-radius: 68px; background: #0b0b0e;
  box-shadow: 0 40px 90px rgba(0,0,0,.6), inset 0 0 0 2px #2c2c33, inset 0 0 0 6px #0b0b0e, inset 0 0 0 7px #3d3d46; }
.ph .screen { position: relative; width: 100%; height: 100%; overflow: hidden; border-radius: 55px;
  background: radial-gradient(120% 80% at 20% 0%, #3a2626 0%, #1a1416 46%, #0d0a0b 100%); }
.ph .island { position: absolute; top: 16px; left: 50%; width: 118px; height: 34px; margin-left: -59px; border-radius: 20px; background: #000; }
.ph .status { position: absolute; top: 20px; left: 40px; right: 40px; display: flex; justify-content: space-between; font: 700 24px "UI"; color: #fff; }
.ph .status b { display: inline-block; width: 40px; height: 18px; border: 2px solid #fff; border-radius: 6px; box-sizing: border-box;
  background: linear-gradient(90deg, #fff 70%, transparent 70%); }
.ph .bar2 { position: absolute; top: 70px; left: 0; right: 0; height: 80px; display: flex; align-items: center; justify-content: center;
  gap: 10px; border-bottom: 1px solid rgba(255,255,255,.1); font: 700 24px "UI"; color: rgba(255,255,255,.75); letter-spacing: .08em; }
.ph .bar2 i { width: 44px; height: 44px; border-radius: 50%; background: linear-gradient(135deg, #2BFF6B, #0f9d3e); }
.ph .thread { position: absolute; top: 170px; left: 22px; right: 22px; display: flex; flex-direction: column; gap: 14px; }
.ph .bub { max-width: 84%; padding: 16px 22px; border-radius: 30px; font: 700 36px/1.2 "UI"; color: #fff;
  animation: ph-bub .38s cubic-bezier(.34,1.56,.64,1) var(--t) both; }
.ph .bub.me { align-self: flex-end; background: #2BFF6B; color: #04140a; border-bottom-right-radius: 10px; transform-origin: 100% 100%; }
.ph .bub.them { align-self: flex-start; background: #30323a; border-bottom-left-radius: 10px; transform-origin: 0 100%; }
@keyframes ph-in { from { opacity: 0; transform: translateY(640px) rotate(-7deg); } to { opacity: 1; transform: rotate(-2deg); } }
@keyframes ph-bub { from { opacity: 0; transform: scale(.4); } to { opacity: 1; transform: none; } }
/* Orbit */
.ob .ring { position: absolute; border-radius: 50%; border: 3px dashed rgba(255,255,255,.26); animation: ob-ring .6s cubic-bezier(.16,1,.3,1) 0s both; }
.ob .core { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; box-sizing: border-box;
  padding: 18px; border-radius: 50%; background: radial-gradient(circle at 35% 30%, rgba(255,255,255,.28), rgba(10,14,20,.88) 62%);
  border: 3px solid #2BFF6B; box-shadow: 0 0 60px rgba(43,255,107,.5), 0 24px 50px rgba(0,0,0,.5);
  font: 900 var(--cs, 40px)/1.02 "Black"; text-transform: uppercase; color: #fff; animation: ob-core .52s cubic-bezier(.34,1.56,.64,1) .08s both; }
.ob .stage3d { position: absolute; inset: 0; perspective: 900px; }
.ob .pill { position: absolute; display: flex; align-items: center; gap: 12px; padding: 14px 26px 12px; border-radius: 40px; white-space: nowrap;
  background: rgba(10,14,20,.9); border: 2px solid rgba(255,255,255,.16); box-shadow: 0 16px 34px rgba(0,0,0,.45);
  font: 700 34px "UI"; text-transform: uppercase; color: #fff; animation: ob-flip .72s cubic-bezier(.23,1,.32,1) var(--t) both; }
.ob .pill i { width: 16px; height: 16px; border-radius: 50%; background: #2BFF6B; box-shadow: 0 0 14px #2BFF6B; }
@keyframes ob-ring { from { opacity: 0; transform: scale(.98) rotate(-6deg); } to { opacity: 1; transform: scale(1.06); } }
@keyframes ob-core { from { opacity: 0; transform: scale(.3); } to { opacity: 1; transform: none; } }
@keyframes ob-flip { 0% { opacity: 0; transform: rotateX(88deg) rotateY(-30deg) translateZ(160px); filter: blur(6px); }
  55% { opacity: 1; transform: rotateX(-6deg) translateY(5px); filter: blur(0); } 78% { transform: rotateX(2deg) translateY(-2px); }
  100% { opacity: 1; transform: none; filter: blur(0); } }
/* UI World */
.ui { position: absolute; transform: translate(-50%, -50%); }
.ui .card { display: flex; align-items: center; gap: 22px; padding: 22px 32px 22px 22px; border-radius: 30px; white-space: nowrap;
  background: rgba(255,255,255,.96); color: #111; box-shadow: 0 22px 44px rgba(0,0,0,.45), 0 0 0 1px rgba(0,0,0,.05);
  transform: rotate(var(--r)); animation: ui-pop .52s cubic-bezier(.34,1.56,.64,1) var(--t) both,
  ui-float 1.6s ease-in-out calc(var(--t) + .52s) 4 alternate forwards; }
.ui .badge { flex: none; width: 84px; height: 84px; border-radius: 20px; display: flex; align-items: center; justify-content: center; background: #2BFF6B; }
.ui .badge svg { width: 48px; height: 48px; }
.ui .lines { display: flex; flex-direction: column; gap: 2px; }
.ui .top { font: 700 26px "UI"; text-transform: uppercase; letter-spacing: .06em; color: #6b6f78; }
.ui .main { font: 900 54px/1.05 "Black"; color: #111; letter-spacing: -.02em; }
@keyframes ui-pop { from { opacity: 0; transform: rotate(var(--r)) scale(.55) translateY(30px); } to { opacity: 1; transform: rotate(var(--r)); } }
@keyframes ui-float { from { transform: rotate(var(--r)) translateY(0); } to { transform: rotate(var(--r)) translateY(-12px); } }
/* Cover Story */
.cv .shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 34%, rgba(0,0,0,0) 58%, rgba(0,0,0,.75) 100%);
  animation: fade-in .3s ease 0s both; }
.cv .frame { position: absolute; inset: 22px; border: 6px solid rgba(255,255,255,.92); border-radius: 4px; animation: cv-frame .42s cubic-bezier(.16,1,.3,1) .1s both; }
.cv .mast { position: absolute; left: 0; right: 0; top: 40px; text-align: center; font: 700 var(--ms, 150px)/.9 "Serif";
  letter-spacing: -.03em; text-transform: uppercase; color: #fff; text-shadow: 0 6px 24px rgba(0,0,0,.4); animation: cv-drop .52s cubic-bezier(.16,1,.3,1) var(--mt, .12s) both; }
.cv .lines { position: absolute; left: 56px; top: 260px; width: 380px; display: flex; flex-direction: column; gap: 22px; }
.cv .cl { animation: cv-slide .46s cubic-bezier(.16,1,.3,1) var(--t) both; }
.cv .cl b { display: block; font: 700 22px "UI"; letter-spacing: .1em; text-transform: uppercase; color: #F5C451; }
.cv .cl span { display: block; font: 900 42px/1.05 "Black"; text-transform: uppercase; color: #fff; -webkit-text-stroke: 6px #000; paint-order: stroke fill; }
.cv .head { position: absolute; left: 56px; right: 56px; bottom: 60px; font: italic 700 var(--hs, 84px)/1 "Serif"; color: #fff;
  text-shadow: 0 6px 22px rgba(0,0,0,.6); animation: cv-rise .56s cubic-bezier(.16,1,.3,1) var(--t) both; }
.cv .head em { font-style: italic; color: #2BFF6B; }
.cv .flash { position: absolute; inset: 0; background: #fff; animation: cv-flash .26s ease-out 0s both; }
@keyframes cv-flash { from { opacity: .95; } to { opacity: 0; } }
@keyframes cv-frame { from { opacity: 0; transform: scale(1.06); } to { opacity: 1; transform: none; } }
@keyframes cv-drop { from { opacity: 0; transform: translateY(-60px); } to { opacity: 1; transform: none; } }
@keyframes cv-slide { from { opacity: 0; transform: translateX(-40px); } to { opacity: 1; transform: none; } }
@keyframes cv-rise { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
/* Paper Cut */
.pc { position: absolute; left: 80px; right: 80px; transform-origin: 50% 0; filter: drop-shadow(0 22px 26px rgba(0,0,0,.45));
  animation: pc-drop .62s cubic-bezier(.16,1,.3,1) 0s both; }
.pc .paper { position: absolute; inset: 0; background: linear-gradient(170deg, #f7f2e8, #e9e0cf); }
.pc .tape { position: absolute; top: -26px; left: 50%; width: 200px; height: 56px; margin-left: -100px; background: rgba(236,222,180,.75);
  transform: rotate(-3deg); box-shadow: 0 2px 6px rgba(0,0,0,.15); }
.pc .title { position: absolute; left: 0; right: 0; top: var(--tt, 60px); display: flex; justify-content: center; gap: 10px 30px; flex-wrap: wrap; padding: 0 20px; }
.pc .wd { display: inline-flex; gap: 6px; white-space: nowrap; }
.pc .ch { display: inline-block; padding: 6px 14px 2px; font: 900 var(--fs, 96px)/1 var(--f); color: var(--fg); background: var(--bg);
  transform: rotate(var(--r)) translateY(var(--y)); box-shadow: 2px 4px 0 rgba(0,0,0,.25); animation: pc-ch .3s cubic-bezier(.34,1.56,.64,1) var(--t) both; }
.pc .ch.gap { background: none; box-shadow: none; width: 22px; }
@keyframes pc-drop { from { opacity: 0; transform: translateY(-90px) rotate(-8deg) scale(1.05); } to { opacity: 1; transform: rotate(-2deg); } }
@keyframes pc-ch { from { opacity: 0; transform: rotate(var(--r)) translateY(var(--y)) scale(.2); } to { opacity: 1; transform: rotate(var(--r)) translateY(var(--y)); } }
/* Digital Zoom (lignes d'écran) et Zoom-Through (éclat) */
.scan { position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(0,0,0,.34) 0 3px, transparent 3px 7px);
  animation: scan .16s linear both; }
@keyframes scan { 0% { opacity: .9; } 100% { opacity: 0; } }
.burst { position: absolute; inset: 0; background: radial-gradient(circle at 50% 40%, rgba(255,255,255,.85), rgba(255,255,255,0) 55%);
  animation: burst .24s ease-out both; }
@keyframes burst { 0% { opacity: 0; } 40% { opacity: .75; } 100% { opacity: 0; } }
/* B-roll, autocollant, détourage */
.kb { position: absolute; inset: 0; overflow: hidden; }
.kb .zoom { position: absolute; inset: 0; animation: kb var(--kd, 2s) linear var(--k0, 0s) both; }
.kb video { position: absolute; left: 0; top: 0; width: 1080px; height: 800px; object-fit: cover; }
@keyframes kb { from { transform: scale(1.02); } to { transform: scale(1.12); } }
.sticker { position: absolute; filter: drop-shadow(8px 0 0 #fff) drop-shadow(-8px 0 0 #fff) drop-shadow(0 8px 0 #fff)
  drop-shadow(0 -8px 0 #fff) drop-shadow(0 22px 26px rgba(0,0,0,.55)); transform-origin: 50% 100%;
  animation: st-in .32s cubic-bezier(.34,1.56,.64,1) 0s both; }
@keyframes st-in { from { transform: scale(.4) rotate(-10deg); opacity: 0; } to { transform: rotate(-3deg); opacity: 1; } }
.wall { position: absolute; white-space: nowrap; }
.wall span { display: block; font: 900 var(--fs, 200px)/.92 "Black"; letter-spacing: -.045em; text-transform: uppercase;
  color: rgba(255,255,255,.94); text-shadow: 0 10px 34px rgba(0,0,0,.45); animation: wall-in .45s cubic-bezier(.16,1,.3,1) var(--t) both,
  kt-out .3s ease-in var(--o) forwards; }
@keyframes wall-in { from { opacity: 0; transform: translateY(40px) scale(.94); filter: blur(10px); } to { opacity: 1; transform: none; filter: blur(0); } }
.gsbg { position: absolute; top: 0; width: 1938px; height: 1090px; object-fit: cover; }
.fbwrap { position: absolute; left: 0; top: 0; width: 1080px; height: 1320px; overflow: hidden; }
.fbpop { position: absolute; left: 0; top: 520px; width: 1080px; height: 800px; animation: fb-pop var(--fd) cubic-bezier(.34,1.3,.64,1) var(--f0) both; }
@keyframes fb-pop { 0% { transform: scale(1); } 22%, 78% { transform: scale(var(--fs, 1.32)); } 100% { transform: scale(1); } }
"""


# ---------------------------------------------------------------------------------------------- mise en page
def top_title(line_a: str, line_b: str, y: int = TITLE_TOP, fa: int = 64, fb: int = 94) -> str:
    return (f'<div class="ttl" style="top:{y}px;--fa:{fa}px;--fb:{fb}px"><span class="a">{line_a}</span>'
            f'<span class="b">{line_b}</span></div>')


# ---------------------------------------------------------------------------------------------- les 16 styles
def headline(lines: list, y: int, d: float = 0.0, kicker: str = "", fs: int = 96, x: int = 56) -> str:
    """Headline Wipe : bandeau rouge qui balaie chaque ligne puis la laisse ; *mot* = mot en rouge."""
    kick = f'<span class="kick" style="--d:{d:.3f}s">{kicker}</span>' if kicker else ""
    rows = []
    for i, text in enumerate(lines):
        html = text
        while "*" in html:
            html = html.replace("*", "<em>", 1).replace("*", "</em>", 1)
        rows.append(f'<div class="line" style="--t:{d + .12 + i * .16:.3f}s"><span class="txt">{html}</span><i class="wipe"></i></div>')
    return f'<div class="hw" style="top:{y}px;--x:{x}px;--fs:{fs}px">{kick}{"".join(rows)}</div>'


def glass(words_: list, y: int, kicker: str = "", fs: int = 70) -> str:
    """Glass Type : panneau givré, mots en cascade sur leur instant ; words_ : (mot, instant local, en rouge ?)."""
    k = f'<div class="k"><i></i>{kicker}</div>' if kicker else ""
    ws = "".join(f'<span class="w{" hl" if hl else ""}" style="--t:{t:.3f}s">{w}</span>' for w, t, hl in words_)
    return f'<div class="gl" style="top:{y}px;--fs:{fs}px"><div class="sheen"></div>{k}<div class="tx">{ws}</div></div>'


def checklist(rows: list, x: int, y: int, w: int, head: str = "", fs: int = 50) -> str:
    """Checklist : rows = (texte, instant d'entrée, instant de la coche)."""
    hd = f'<div class="hd"><i></i>{head}</div>' if head else ""
    body = "".join(f'<div class="row{" first" if i == 0 else ""}" style="--t:{t:.3f}s;--c:{c:.3f}s"><span class="box">'
                   f'<i class="fill"></i><span class="mk">{CHECK_PATH}</span></span><span class="lb">{label}</span></div>'
                   for i, (label, t, c) in enumerate(rows))
    return f'<div class="ck" style="left:{x}px;top:{y}px;width:{w}px;--fs:{fs}px">{hd}{body}</div>'


def digits(text: str, t: float) -> str:
    """Compteur : chaque chiffre défile de 0 à sa valeur (décalé), les autres caractères restent fixes."""
    out = []
    for i, ch in enumerate(text):
        if ch.isdigit():
            col = "".join(f"<span>{k}</span>" for k in range(int(ch) + 1))
            out.append(f'<span class="dig"><span class="c" style="--lh:1em;--n:{int(ch)};--t:{t + i * .06:.3f}s">{col}</span></span>')
        else:
            out.append(ch)
    return "".join(out)


def chart(title: str, bars: list, x: int, y: int, w: int, ph: int = 330, bw: int = 170, vs: int = 72) -> str:
    """Chart Grow : bars = (étiquette, hauteur 0-1, valeur affichée, instant)."""
    cols = "".join(f'<div class="col" style="--h:{h * 100:.0f}%;--t:{t:.3f}s"><i class="bar"></i>'
                   f'<span class="val">{digits(v, t)}</span><span class="lbl">{lab}</span></div>' for lab, h, v, t in bars)
    return (f'<div class="cg" style="left:{x}px;top:{y}px;width:{w}px;--ph:{ph}px;--bw:{bw}px;--vs:{vs}px">'
            f'<div class="ct">{title}</div><div class="plot"><div class="grid"></div>{cols}</div><div class="foot"></div></div>')


def doodle_arrow(x0: float, y0: float, x1: float, y1: float, bend: float = .25) -> str:
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cx, cy = mx - (y1 - y0) * bend, my + (x1 - x0) * bend
    ang = math.atan2(y1 - cy, x1 - cx)
    h1 = (x1 - 46 * math.cos(ang - .45), y1 - 46 * math.sin(ang - .45))
    h2 = (x1 - 46 * math.cos(ang + .45), y1 - 46 * math.sin(ang + .45))
    return (f"M {x0:.0f} {y0:.0f} Q {cx:.0f} {cy:.0f} {x1:.0f} {y1:.0f} M {h1[0]:.0f} {h1[1]:.0f} L {x1:.0f} {y1:.0f} "
            f"L {h2[0]:.0f} {h2[1]:.0f}")


def doodle_circle(cx: float, cy: float, rx: float, ry: float) -> str:
    return (f"M {cx + rx * .95:.0f} {cy - ry * .45:.0f} C {cx + rx * 1.1:.0f} {cy + ry * .9:.0f}, {cx - rx * .9:.0f} {cy + ry * 1.15:.0f}, "
            f"{cx - rx:.0f} {cy + ry * .1:.0f} S {cx + rx * .2:.0f} {cy - ry * 1.15:.0f}, {cx + rx * 1.05:.0f} {cy - ry * .2:.0f}")


def doodle_line(x: float, y: float, w: float) -> str:
    return f"M {x:.0f} {y + 10:.0f} C {x + w * .3:.0f} {y - 6:.0f}, {x + w * .6:.0f} {y + 18:.0f}, {x + w:.0f} {y:.0f}"


def doodle(path: str, t: float, color: str = "#fff", dur: float = .5) -> str:
    """Doodle Boil : trait dessiné à la main (révélé de gauche à droite), qui tremble ensuite."""
    return f'<div class="dd" style="--t:{t:.3f}s;--c:{color};--dur:{dur}s"><svg viewBox="0 0 1080 800"><path d="{path}"/></svg></div>'


def doodle_label(text: str, x: int, y: int, t: float, color: str = "#fff", fs: int = 64) -> str:
    return f'<span class="ddl" style="left:{x}px;top:{y}px;--t:{t:.3f}s;--c:{color};--fs:{fs}px">{text}</span>'


def phone(bubbles: list, side: str = "right") -> str:
    """Phone Mockup : le téléphone monte du bas, les bulles arrivent sur leur instant ; bubbles = (texte, instant, 'me'|'them')."""
    th = "".join(f'<span class="bub {who}" style="--t:{t:.3f}s">{txt}</span>' for txt, t, who in bubbles)
    return (f'<div class="ph {side}"><div class="wrap"><div class="body"><div class="screen"><div class="island"></div>'
            f'<div class="status"><span>9:41</span><b></b></div><div class="bar2"><i></i></div><div class="thread">{th}</div>'
            '</div></div></div></div>')


def orbit(center: str, pills: list, ring: tuple, core: tuple, cs: int = 40) -> str:
    """Orbit : pastilles qui basculent en 3D sur leurs places fixes ; pills = (texte, instant, x, y)."""
    rx, ry, rw, rh = ring
    cx, cy, cd = core
    ps = "".join(f'<span class="pill" style="left:{x}px;top:{y}px;--t:{t:.3f}s"><i></i>{txt}</span>' for txt, t, x, y in pills)
    return (f'<div class="ob"><div class="ring" style="left:{rx}px;top:{ry}px;width:{rw}px;height:{rh}px"></div>'
            f'<div class="stage3d">{ps}</div><div class="core" style="left:{cx}px;top:{cy}px;width:{cd}px;height:{cd}px;--cs:{cs}px">'
            f'{center}</div></div>')


MESSAGE_ICON = ('<svg viewBox="0 0 40 40"><path d="M6 8h28a3 3 0 0 1 3 3v15a3 3 0 0 1-3 3H17l-8 7v-7H6a3 3 0 0 1-3-3V11a3 3 0 0 1 3-3z" '
                'fill="#fff"/></svg>')


def ui_card(top: str, main: str, x: int, y: int, t: float, rot: float = -3, icon: str = MESSAGE_ICON) -> str:
    """UI World : carte d'interface qui surgit puis flotte."""
    return (f'<div class="ui" style="left:{x}px;top:{y}px"><div class="card" style="--t:{t:.3f}s;--r:{rot}deg">'
            f'<span class="badge">{icon}</span><span class="lines"><span class="top">{top}</span>'
            f'<span class="main">{main}</span></span></div></div>')


def cover(mast: str, lines: list, head: str, head_t: float, mast_t: float = .12, ms: int = 150, hs: int = 84) -> str:
    """Cover Story : couverture posée sur l'image qui continue ; lines = (étiquette, texte, instant)."""
    cl = "".join(f'<div class="cl" style="--t:{t:.3f}s"><b>{a}</b><span>{b}</span></div>' for a, b, t in lines)
    h = head
    while "*" in h:
        h = h.replace("*", "<em>", 1).replace("*", "</em>", 1)
    return (f'<div class="cv"><div class="shade"></div><div class="frame"></div>'
            f'<div class="mast" style="--ms:{ms}px;--mt:{mast_t:.3f}s">{mast}</div>'
            f'<div class="lines">{cl}</div><div class="head" style="--t:{head_t:.3f}s;--hs:{hs}px">{h}</div><div class="flash"></div></div>')


PAPER_FACES = [("Black", "#111", "#F3ECD9"), ("Serif", "#fff", "#FF3B3B"), ("Impact", "#111", "#F5C451"),
               ("Black", "#fff", "#111"), ("Serif", "#111", "#fff")]


def paper(text: str, y: int, h: int, d: float = 0.0, fs: int = 96, seed: int = 3, title_top: int = 60) -> str:
    """Paper Cut : une feuille déchirée tombe et révèle un titre en lettres découpées (une lettre, une police)."""
    rnd = random.Random(seed)
    tear = ["0% 4%"] + [f"{p}% {rnd.uniform(0, 7):.1f}%" for p in range(6, 100, 6)] + ["100% 3%", "100% 97%"] + \
           [f"{p}% {100 - rnd.uniform(0, 7):.1f}%" for p in range(94, 0, -6)] + ["0% 96%"]
    words_, i = [], 0
    for word in text.split():
        chars = []
        for ch in word:
            f, fg, bg = PAPER_FACES[rnd.randrange(len(PAPER_FACES))]
            chars.append(f'<span class="ch" style="--f:{f};--fg:{fg};--bg:{bg};--r:{rnd.uniform(-7, 7):.1f}deg;'
                         f'--y:{rnd.uniform(-8, 8):.0f}px;--t:{d + .25 + i * .045:.3f}s">{ch}</span>')
            i += 1
        words_.append(f'<span class="wd">{"".join(chars)}</span>')
    return (f'<div class="pc" style="top:{y}px;height:{h}px;--fs:{fs}px;--tt:{title_top}px">'
            f'<div class="paper" style="clip-path:polygon({",".join(tear)})"></div><div class="tape"></div>'
            f'<div class="title">{"".join(words_)}</div></div>')


def digital_zoom(t: float, base: float, factor: float = 1.35, hold: float = .5) -> tuple:
    """Digital Zoom : échelle (points de caméra), glitch de couleur et calque de lignes d'écran (instant monté t)."""
    scale = [(t - .001, base), (t, base * factor), (t + hold, base * factor), (t + hold + .38, base)]
    glitch = [(t - .001, 0), (t, 1), (t + .14, 0)]
    return scale, glitch


def zoom_through_out(cut: float, base: float) -> tuple:
    """Zoom-Through, plan sortant : zoom avant flou sur les 0,25 dernières secondes."""
    return [(cut - .25, base), (cut, base * 1.6)], [(cut - .25, 0), (cut, 16)]


def zoom_through_in(cut: float, base: float) -> tuple:
    """Zoom-Through, plan entrant : arrive de 1,25 x la base en se précisant (0,35 s)."""
    return [(cut, base * 1.25), (cut + .12, base * 1.08), (cut + .35, base)], [(cut, 16), (cut + .35, 0)]


def pull_back(t0: float, t1: float, start: float = 1.45, end: float = 1.0) -> list:
    """Pull-Back Reveal : départ serré puis recul freiné (amorti expo approché par paliers)."""
    span = t1 - t0
    return [(t0 + span * k, end + (start - end) * (1 - p)) for k, p in
            ((0, 0), (.1, .38), (.22, .62), (.4, .82), (.65, .94), (1, 1))]


def logo(name: str, x: int, y: int, d: float, size: int = 150) -> str:
    """Logo d'une marque citée (assets/logos/<name>.svg, licence dans assets/sfx_web/LICENSES.md) dans une tuile Kinetic."""
    svg = (S.ROOT / "assets" / "logos" / f"{name}.svg").read_text(encoding="utf-8")
    return S.tile(re.sub(r'\sstyle="[^"]*"', "", svg), x, y, d, size)


# ---------------------------------------------------------------------------------------------- B-roll, détourage
def broll_file(name: str, src_start: float, dur: float) -> str:
    """Extrait (une fois) un plan muet de la vidéo source dans assets/video, puis le copie dans le projet du clip."""
    root = S.ROOT / "assets" / "video" / f"broll_{name}.mp4"
    if not root.is_file():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{src_start:.3f}", "-i", str(FULL_SOURCE), "-t", f"{dur:.3f}",
                        "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", str(root)], check=True)
    shutil.copy2(root, S.OUT / "assets" / "video" / root.name)
    return f"assets/video/{root.name}"


def broll(name: str, src_start: float, start: float, end: float, juvon: str = "partial") -> str:
    """Plan de B-roll plein cadre dans la bande, léger zoom continu ; son coupé.
    juvon : yes | partial | no, Juvon visible dans le plan (contrôle des 75 %, tools/check_rules.py)."""
    src = broll_file(name, src_start, end - start + .2)
    return (f'<div class="kb"><div class="zoom" style="--kd:{end - start:.3f}s;--k0:{start:.3f}s">'
            f'<video id="br-{name}" class="clip" src="{src}" muted playsinline data-start="{start:.3f}" '
            f'data-duration="{end - start:.3f}" data-media-start="0" data-track-index="1" data-volume="0" '
            f'data-juvon="{juvon}"></video></div></div>')


def matte_file(raw_video: Path, name: str, a: float, b: float) -> str:
    """Vidéo détourée (WebM alpha) de la source du clip entre a et b (secondes source), mise en cache."""
    root = S.ROOT / "assets" / "video" / f"{name}.webm"
    if not root.is_file():
        subprocess.run([str(VENV_PY), str(S.ROOT / "tools" / "matte.py"), str(raw_video), f"{a:.3f}", f"{b:.3f}", str(root)],
                       check=True)
    shutil.copy2(root, S.OUT / "assets" / "video" / root.name)
    return f"assets/video/{root.name}"


def sticker_file(raw_video: Path, name: str, at: float) -> tuple:
    root = S.ROOT / "assets" / "img" / f"{name}.png"
    if not root.is_file():
        subprocess.run([str(VENV_PY), str(S.ROOT / "tools" / "matte.py"), str(raw_video), f"{at:.3f}", f"{at + .1:.3f}",
                        str(root)], check=True)
    shutil.copy2(root, S.OUT / "assets" / "img" / root.name)
    import cv2
    h, w = cv2.imread(str(root), cv2.IMREAD_UNCHANGED).shape[:2]
    return f"assets/img/{root.name}", w, h


def cutout_tag(cid: str, src: str, start: float, end: float, left: float, track: int = 4) -> str:
    """Vidéo détourée posée dans l'enveloppe caméra (même décalage que la vidéo d'origine)."""
    return (f'<video id="{cid}" class="clip" src="{src}" muted playsinline data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-media-start="0" data-track-index="{track}" data-volume="0" style="left:{left}px"></video>')


def wall_tag(cid: str, lines_: list, x: int, y: int, start: float, end: float, fs: int = 200, track: int = 3) -> str:
    """Couch Wall : texte peint dans le décor (coordonnées de la vidéo dans l'enveloppe), derrière la personne détourée."""
    spans = "".join(f'<span style="--t:{.05 + i * .12:.3f}s;--o:{end - start - .3:.3f}s">{line}</span>' for i, line in enumerate(lines_))
    return S.clip_tag("div", cid, start, end, track, spans, "wall", f' style="left:{x}px;top:{y}px;--fs:{fs}px"')


def green_bg_tag(cid: str, img: str, start: float, end: float, left: float, track: int = 3) -> str:
    return S.clip_tag("img", cid, start, end, track, "", "gsbg", f' src="{img}" alt="" style="left:{left}px"')


def still_from_source(name: str, src_t: float) -> str:
    """Image fixe de la vidéo source (fond de Green Screen), dans assets/img."""
    root = S.ROOT / "assets" / "img" / f"{name}.jpg"
    if not root.is_file():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{src_t:.3f}", "-i", str(FULL_SOURCE), "-frames:v", "1",
                        "-q:v", "2", str(root)], check=True)
    shutil.copy2(root, S.OUT / "assets" / "img" / root.name)
    return f"assets/img/{root.name}"


def frame_break(cam: str, camera: S.Camera, cut_src: str, start: float, end: float, left: float, anchor: tuple,
                factor: float = 1.32) -> str:
    """Frame Break : la personne détourée grossit depuis le bas du corps et passe par-dessus la barre du haut.
    Le conteneur rejoue l'animation de la caméra du plan, hors de la bande (pas de découpe)."""
    ox, oy = camera.origin
    return (f'<div class="fbwrap"><div class="fbpop" style="transform-origin:{anchor[0]}px {anchor[1]}px;--f0:{start:.3f}s;'
            f'--fd:{end - start:.3f}s;--fs:{factor}"><div class="cam" style="transform-origin:{ox}px {oy}px;'
            f'animation:{cam}-move var(--dur-all) linear both">'
            + cutout_tag(f"fb-{cam}", cut_src, start, end, left, 7) + '</div></div></div>')


def prepare(name: str, raw: str) -> Path:
    """Projet du clip : vidéo bipée (soft.bleep_source) copiée dans le projet, polices et fichiers de base."""
    soft.use_cancun()
    censored = soft.bleep_source(raw, name, soft.bleep_spans(raw))
    S.prepare_project(name)
    shutil.copy2(censored, S.OUT / "assets" / "video" / censored.name)
    return censored


def page(name: str, title: str, edit: S.Edit, cams: dict, cameras: dict, overlays: list, canvas: list, tones: dict,
         sfx: list, raw: str, corrections: dict = None, topbar: str = "") -> str:
    ws = S.words(raw, edit)
    caps = S.captions(ws, edit.duration, [], tones, {**soft.PROFANITY, **(corrections or {})}, top=CAPTION_TOP)
    css = PRO_CSS + f"\n:root {{ --dur-all: {edit.duration}s; }}\n" + HOUSE_CSS + topbar_css(topbar)
    return S.page(name.replace("_", "-"), f"{name} — {title}", edit.duration, cams, cameras, overlays,
                  caps + "\n" + "\n".join(canvas), S.sfx_tags(sfx), f"<span>{topbar}</span>" if topbar else "", css)


def write(html: str, edit: S.Edit, sfx: list) -> None:
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{S.OUT.name}/index.html écrit, {edit.duration} s, {len(sfx)} sons")
