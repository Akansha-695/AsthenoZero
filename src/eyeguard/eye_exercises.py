"""Interactive ophthalmic eye relaxation exercises and vision gym routines."""

from __future__ import annotations


EYE_EXERCISES = [
    {
        "id": "figure_eight",
        "title": "Figure-8 Smooth Pursuit",
        "category": "Extraocular Movement Break",
        "grade": "General health",
        "duration_seconds": 60,
        "icon": "♾️",
        "summary": "Follow a gentle moving beacon along an infinity path during a screen break to rest static gaze.",
        "clinical_benefit": "General visual movement break to step away from fixed close-up reading; not a treatment for eye disease.",
        "steps": [
            "Keep your head still, facing comfortably forward.",
            "Follow the moving dot with your eyes as it traces a wide figure-8.",
            "Blink naturally and stop immediately if you feel dizzy or strained.",
            "Complete 30 seconds clockwise, then reverse direction for 30 seconds.",
        ],
    },
    {
        "id": "blink_squeeze",
        "title": "Deliberate Full Blink Drill",
        "category": "Ocular Surface & Blinking",
        "grade": "Supported",
        "duration_seconds": 45,
        "icon": "💧",
        "summary": "Gentle, complete eyelid closures to counteract reduced or partial blinking during screen work.",
        "clinical_benefit": "Supports complete eyelid closure to spread the tear film smoothly (TFOS DEWS II; Sheppard & Wolffsohn, 2018).",
        "steps": [
            "Close both eyes gently for 2 seconds (normal full close).",
            "Open your eyes comfortably for 2 seconds.",
            "Close your eyes again and gently close slightly firmer—never painfully tight—for 2 seconds.",
            "Open and relax for 2 seconds.",
            "Repeat smoothly 5 to 6 times.",
        ],
    },
    {
        "id": "near_far",
        "title": "Near-Far Focus Break (20-20-20 Style)",
        "category": "Distance Gaze Break",
        "grade": "Supported",
        "duration_seconds": 60,
        "icon": "🎯",
        "summary": "Look away from your screen toward a distant object (~20 feet away) to give near-focusing muscles a break.",
        "clinical_benefit": "Looking at distant objects helps rest near-point focusing during screen sessions (AAO; Talens-Estarelles et al.).",
        "steps": [
            "Hold your thumb or look briefly at a near point for a couple of seconds.",
            "Shift your gaze out a window or across the room to an object at least 20 feet (6 meters) away for 20 seconds.",
            "Blink naturally throughout; avoid straining.",
            "Repeat gently 2–3 times during breaks.",
        ],
    },
    {
        "id": "palming",
        "title": "Palming (Gentle Darkness Rest)",
        "category": "Traditional Relaxation",
        "grade": "Traditional only",
        "duration_seconds": 60,
        "icon": "🤲",
        "summary": "Traditional yoga rest cupping warm hands lightly over closed eyes without pressure.",
        "clinical_benefit": "Traditional only — gives eyes a quiet break from screen brightness; no clinical trial proves visual recovery.",
        "steps": [
            "Wash hands first, then rub your palms together for 10–15 seconds until gently warm.",
            "Close your eyes and cup your palms lightly over the bony eye sockets.",
            "Rest the heels of your palms gently on your cheekbones.",
            "Do NOT press on your eyeballs; breathe calmly for 30–60 seconds.",
        ],
    },
    {
        "id": "orbital_compass",
        "title": "Gentle Gaze Range Stretch",
        "category": "Traditional Movement Break",
        "grade": "Traditional only",
        "duration_seconds": 45,
        "icon": "🧭",
        "summary": "Slow, gentle directional gaze pauses during breaks away from your monitor.",
        "clinical_benefit": "Traditional only — offers a brief movement break from fixed screen staring; avoid extreme painful stretches.",
        "steps": [
            "Keep your head upright and comfortable.",
            "Look gently UP within comfort for 3 seconds, then return to center.",
            "Look gently DOWN within comfort for 3 seconds, then return to center.",
            "Look gently LEFT and RIGHT within comfort for 3 seconds each, blinking naturally.",
        ],
    },
]


def render_figure_eight_animation() -> str:
    """Render an interactive animated glowing SVG figure-8 infinity pursuit path."""
    return """<div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 16px; padding: 24px; text-align: center; margin: 16px 0; box-shadow: 0 8px 32px rgba(0,0,0,0.4);">
<div style="font-weight: 700; font-size: 1.1rem; color: #38BDF8; margin-bottom: 6px;">
♾️ Smooth Pursuit Infinity Tracker
</div>
<div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 16px;">
Keep your head comfortable and still. Follow the glowing dot smoothly with your eyes and blink naturally.
</div>
<svg viewBox="0 0 400 180" width="100%" style="max-width: 420px; display: block; margin: 0 auto;">
  <defs>
    <radialGradient id="beaconGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="1"/>
      <stop offset="50%" stop-color="#06B6D4" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#06B6D4" stop-opacity="0"/>
    </radialGradient>
    <path id="infinityPath" d="M 200,90 C 260,20 360,20 360,90 C 360,160 260,160 200,90 C 140,20 40,20 40,90 C 40,160 140,160 200,90 Z" />
  </defs>
  <use href="#infinityPath" fill="none" stroke="rgba(56, 189, 248, 0.25)" stroke-width="3" stroke-dasharray="6,6"/>
  <circle r="14" fill="url(#beaconGlow)">
    <animateMotion dur="8s" repeatCount="indefinite">
      <mpath href="#infinityPath"/>
    </animateMotion>
  </circle>
  <circle r="5" fill="#FFFFFF">
    <animateMotion dur="8s" repeatCount="indefinite">
      <mpath href="#infinityPath"/>
    </animateMotion>
  </circle>
</svg>
<div style="font-size: 0.78rem; color: #64748B; margin-top: 12px;">
8-second continuous cycle &bull; 100% client-side CSS/SVG smooth pursuit animation
</div>
</div>"""


def render_blink_squeeze_animation() -> str:
    """Render an interactive CSS/SVG breathing & blinking rhythm guide."""
    return """<div style="background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(16, 185, 129, 0.3); border-radius: 16px; padding: 24px; text-align: center; margin: 16px 0; box-shadow: 0 8px 32px rgba(0,0,0,0.4);">
<div style="font-weight: 700; font-size: 1.1rem; color: #10B981; margin-bottom: 6px;">
💧 Deliberate Full Blink Rhythm Guide
</div>
<div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 18px;">
Follow the visual ring to practice slow, complete blinks during breaks.
</div>
<style>
@keyframes blinkCycle {
  0%, 20% { transform: scaleY(1); background: rgba(16, 185, 129, 0.2); border-color: #10B981; }
  30%, 50% { transform: scaleY(0.15); background: rgba(56, 189, 248, 0.4); border-color: #38BDF8; }
  60%, 80% { transform: scaleY(0.05); background: rgba(245, 158, 11, 0.6); border-color: #F59E0B; }
  90%, 100% { transform: scaleY(1); background: rgba(16, 185, 129, 0.2); border-color: #10B981; }
}
.blink-visual-eye {
  width: 140px;
  height: 70px;
  margin: 24px auto;
  border-radius: 50%;
  border: 3px solid #10B981;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: blinkCycle 8s infinite ease-in-out;
  box-shadow: 0 0 24px rgba(16, 185, 129, 0.25);
}
.blink-pupil {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #38BDF8;
}
</style>
<div class="blink-visual-eye">
  <div class="blink-pupil"></div>
</div>
<div style="display:flex; justify-content:center; gap: 16px; font-size: 0.8rem; color: #CBD5E1; flex-wrap: wrap; margin-top: 12px;">
  <span style="color:#10B981;">● 1. Open (2s)</span>
  <span style="color:#38BDF8;">● 2. Gentle Close (2s)</span>
  <span style="color:#F59E0B;">● 3. Full Apposition (2s)</span>
  <span style="color:#10B981;">● 4. Relax Open (2s)</span>
</div>
</div>"""
