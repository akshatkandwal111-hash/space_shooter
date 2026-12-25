import json

import streamlit as st
from google import genai

MODEL = "gemini-3.5-flash-lite"

st.title("Space Shooter")
st.write("Click the game. Move: W A S D or controller stick. Fire: Space or A button.")

if "boss" not in st.session_state:
    st.session_state.boss = {"name": "Mega Cruiser", "taunt": "You shall not pass!"}

key = st.sidebar.text_input("Gemini API key (optional)", type="password")
if st.sidebar.button("Create a new boss with AI"):
    if not key:
        st.sidebar.warning("Paste your API key first.")
    else:
        try:
            client = genai.Client(api_key=key)
            reply = client.interactions.create(
                model=MODEL,
                input="Invent an original space game boss. Reply with JSON only: "
                '{"name": "max 3 words", "taunt": "max 8 words"}',
            )
            text = reply.output_text
            data = json.loads(text[text.find("{"): text.rfind("}") + 1])
            st.session_state.boss = {"name": str(data["name"]), "taunt": str(data["taunt"])}
            st.sidebar.success("New boss ready!")
        except Exception as error:
            st.sidebar.error(f"Could not reach Gemini: {error}")

GAME = """
<canvas id="c" width="480" height="600" tabindex="0"
 style="background:#0a0a1e;display:block;margin:auto;max-width:100%"></canvas>
<script>
const BOSS = __BOSS__;
const c = document.getElementById("c"), x = c.getContext("2d");
const keys = {};
let p, shots, bad, ships, score, kills, lives, boss, state, t, cool, safe;

let sparks = [], winT = 0;

function reset() {
  sparks = []; winT = 0;
  p = {x: 240, y: 550}; shots = []; bad = []; ships = [];
  score = 0; kills = 0; lives = 5; boss = null; state = "start";
  t = 0; cool = 0; safe = 0;
}

c.onclick = () => { c.focus(); if (state == "start") state = "play"; };
c.onkeydown = e => {
  keys[e.code] = true;
  if (e.code == "KeyR" && (state == "lost" || state == "won")) reset();
  e.preventDefault();
};
c.onkeyup = e => keys[e.code] = false;
c.onblur = () => { for (const k in keys) keys[k] = false; };

const near = (a, b, w, h) => Math.abs(a.x - b.x) < w && Math.abs(a.y - b.y) < h;

function hurt() {
  if (safe > 0) return;
  lives--; safe = 60;
  if (lives <= 0 && state == "play") { state = "lost"; explode(); }
}

const stars = Array.from({length: 90}, () => ({x: Math.random() * 480,
  y: Math.random() * 600, v: 0.3 + Math.random() * 1.7}));
let pad = {x: 0, y: 0, fire: false};

function readPad() {   // game controller: stick or D-pad, A fires, Start begins
  const g = [...(navigator.getGamepads ? navigator.getGamepads() : [])].find(Boolean);
  if (!g) { pad = {x: 0, y: 0, fire: false}; return; }
  const on = i => !!g.buttons[i]?.pressed;
  const tilt = v => Math.abs(v) > 0.25 ? v : 0;
  pad.x = tilt(g.axes[0] || 0) || on(15) - on(14);
  pad.y = tilt(g.axes[1] || 0) || on(13) - on(12);
  pad.fire = on(0);
  if (on(9) && state != "play") { if (state != "start") reset(); state = "play"; }
}

function celebrate() {
  winT++;
  p.y -= 4;   // our ship flies forward
  if (winT % 20 == 1 && winT < 400) {   // a new cracker bursts
    const cx = 60 + Math.random() * 360, cy = 80 + Math.random() * 300;
    const color = `hsl(${Math.random() * 360}, 100%, 65%)`;
    for (let i = 0; i < 40; i++) {
      const a = i / 40 * Math.PI * 2, v = 1 + Math.random() * 3;
      sparks.push({x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 60, color});
    }
  }
  for (const k of sparks) { k.x += k.vx; k.y += k.vy; k.vy += 0.04; k.life--; }
  sparks = sparks.filter(k => k.life > 0);
}

function explode() {   // one burst of fire where our ship is
  for (let i = 0; i < 80; i++) {
    const a = Math.random() * Math.PI * 2, v = 0.5 + Math.random() * 5;
    const color = ["#ff3b1f", "#ff9632", "#ffdc32", "#ffffff"][i % 4];
    sparks.push({x: p.x, y: p.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v,
                 life: 30 + Math.random() * 60, color});
  }
}

function crash() {
  winT++;
  if (winT == 20 || winT == 40) explode();   // two more blasts
  for (const k of sparks) { k.x += k.vx; k.y += k.vy; k.life--; }
  sparks = sparks.filter(k => k.life > 0);
}

function update() {
  readPad();
  for (const s of stars) { s.y = (s.y + s.v) % 600; }
  if (state == "won") celebrate();
  if (state == "lost") crash();
  if (state != "play") return;
  t++; cool--; safe--;
  p.x += ((keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0) || pad.x) * 6;
  p.y += ((keys.KeyS ? 1 : 0) - (keys.KeyW ? 1 : 0) || pad.y) * 6;
  p.x = Math.max(18, Math.min(462, p.x));
  p.y = Math.max(300, Math.min(580, p.y));
  if ((keys.Space || pad.fire) && cool <= 0) { shots.push({x: p.x, y: p.y - 20}); cool = 10; }

  if (t % 80 == 0) {   // yellow ships just pass by
    const left = Math.random() < 0.5;
    ships.push({red: false, x: left ? -20 : 500, y: 50 + Math.random() * 220,
                vx: left ? 2.5 : -2.5, hp: 1});
  }
  if (!boss && t % 90 == 45 && ships.filter(s => s.red).length < 4)
    ships.push({red: true, x: 40 + Math.random() * 400, y: -20, vx: 1.5, hp: 2});

  for (const s of ships) {
    s.x += s.vx;
    if (!s.red) continue;
    if (s.y < 100) s.y += 1.5;
    if (s.x < 20 || s.x > 460) s.vx *= -1;
    if (t % 75 == 0) bad.push({x: s.x, y: s.y + 15, vx: (p.x - s.x) / 100, vy: 4});
  }

  if (!boss && kills >= 20) boss = {x: 240, y: -80, vx: 2, hp: 150};
  if (boss) {
    if (boss.y < 100) boss.y += 1;
    else {
      boss.x += boss.vx;
      if (boss.x < 110 || boss.x > 370) boss.vx *= -1;
      if (t % 55 == 0)   // 4 nozzles blast together
        for (const dx of [-80, -30, 30, 80])
          bad.push({x: boss.x + dx, y: boss.y + 55, vx: dx / 80, vy: 4});
    }
  }

  for (const b of shots) {
    b.y -= 10;
    if (boss && !b.used && near(b, boss, 100, 45)) {
      b.used = true; boss.hp--;
      if (boss.hp <= 0) { score += 500; state = "won"; bad = []; ships = []; shots = []; safe = 0; }
    }
    for (const s of ships) {
      if (b.used || s.hp <= 0 || !near(b, s, 20, 16)) continue;
      b.used = true; s.hp--;
      if (s.hp <= 0) {
        score += s.red ? 20 : 10;
        if (s.red) kills++;
      }
    }
  }
  for (const b of bad) {
    b.x += b.vx; b.y += b.vy;
    if (near(b, p, 16, 18)) { b.used = true; hurt(); }
  }
  if (boss && near(p, boss, 110, 60)) hurt();

  shots = shots.filter(b => !b.used && b.y > 0);
  bad = bad.filter(b => !b.used && b.y < 610);
  ships = ships.filter(s => s.hp > 0 && s.x > -40 && s.x < 520);
}

function shape(color, points) {
  x.fillStyle = color; x.beginPath();
  for (const [a, b] of points) x.lineTo(a, b);
  x.fill();
}

function ship(px, py, color, dir) {   // dir: -1 faces up, 1 faces down
  x.save(); x.translate(px, py); x.scale(1, -dir);
  shape("#ff8c1a", [[-6, 12], [0, 20 + Math.random() * 9], [6, 12]]);   // flame
  shape(color, [[0, -22], [6, -4], [22, 10], [22, 15], [6, 9], [4, 14],
                [-4, 14], [-6, 9], [-22, 15], [-22, 10], [-6, -4]]);
  shape("#e8f6ff", [[0, -12], [4, 0], [0, 5], [-4, 0]]);                // cockpit
  x.restore();
}

function write(text, y, size) {
  x.fillStyle = "white"; x.font = size + "px sans-serif";
  x.textAlign = "center"; x.fillText(text, 240, y, 460);
}

function draw() {
  x.clearRect(0, 0, 480, 600);
  x.fillStyle = "white";
  for (const s of stars) x.fillRect(s.x, s.y, s.v, s.v);
  if (state != "lost" && (safe <= 0 || safe % 10 < 5)) ship(p.x, p.y, "#3cc8ff", -1);
  for (const s of ships) ship(s.x, s.y, s.red ? "#ff5050" : "#ffdc32", 1);
  x.fillStyle = "#7dff7d"; for (const b of shots) x.fillRect(b.x - 2, b.y, 4, 12);
  x.fillStyle = "#ff9632"; for (const b of bad) x.fillRect(b.x - 4, b.y, 8, 8);
  if (boss && state != "won") {
    const bx = boss.x, by = boss.y;
    shape("#a03cc8", [[bx - 115, by - 40], [bx + 115, by - 40], [bx, by + 65]]);
    shape("#5a1e78", [[bx - 55, by - 30], [bx + 55, by - 30], [bx, by + 30]]);
    shape("#ff4060", [[bx - 14, by - 14], [bx + 14, by - 14], [bx, by + 8]]);
    x.fillStyle = "#ccc";   // 4 guns
    for (const dx of [-80, -30, 30, 80]) {   // barrels start at the hull
      const top = 57 - Math.abs(dx) * 105 / 115;
      x.fillRect(bx + dx - 6, by + top, 12, 58 - top);
    }
    x.fillStyle = "red"; x.fillRect(90, 40, boss.hp * 2, 10);
    write(BOSS.name + ": " + BOSS.taunt, 70, 16);
  }
  write(`Score ${score}   Lives ${lives}   Red kills ${kills}/20`, 24, 18);
  if (state == "start") write("Click to start", 300, 30);
  if (state == "lost" && winT > 100) {
    write("Game finished. You lost!", 290, 34);
    write("Press R to play again", 330, 18);
  }
  for (const k of sparks) { x.fillStyle = k.color; x.fillRect(k.x, k.y, 4, 4); }
  if (state == "won" && winT > 160) {
    write("Game finished. You won!", 290, 34);
    write("Press R to play again", 330, 18);
  }
}

let last = performance.now(), extra = 0;
function loop(now) {
  extra += Math.min(now - last, 100); last = now;
  while (extra >= 1000 / 60) { update(); extra -= 1000 / 60; }
  draw();
  requestAnimationFrame(loop);
}
reset();
requestAnimationFrame(loop);
</script>
"""

boss_json = json.dumps(st.session_state.boss).replace("<", "\\u003c")
st.iframe(GAME.replace("__BOSS__", boss_json), height=620)
