const listEl = document.getElementById('list');
const form = document.getElementById('addForm');

function initAudioContext() {
  if (!window._audioCtx) {
    try {
      window._audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    } catch (e) {
      console.warn('Unable to create audio context:', e);
      return;
    }
  }

  if (window._audioCtx && window._audioCtx.state === 'suspended') {
    window._audioCtx.resume().catch(() => {});
  }
}

document.addEventListener('click', initAudioContext, { once: false });
document.addEventListener('keydown', initAudioContext, { once: false });
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') initAudioContext();
});

async function fetchReminders() {
  const res = await fetch('/api/reminders');
  return res.json();
}

function daysArrayToString(arr) {
  return arr.join(',');
}

function parseDaysString(s) {
  if (!s) return [];
  return s.split(',').filter(Boolean);
}

function render(reminders) {
  listEl.innerHTML = '';
  reminders.forEach(r => {
    const li = document.createElement('li');
    li.textContent = `${r.title} — ${r.time} ${r.days ? '(' + r.days + ')' : ''}`;
    const del = document.createElement('button');
    del.textContent = 'Delete';
    del.onclick = async () => {
      await fetch(`/api/reminders/${r.id}`, { method: 'DELETE' });
      load();
    };
    li.appendChild(del);
    listEl.appendChild(li);
  });
}

async function load() {
  const reminders = await fetchReminders();
  window._reminders = reminders;
  render(reminders);
}

form.addEventListener('submit', async e => {
  e.preventDefault();
  const title = document.getElementById('title').value.trim();
  const time = document.getElementById('time').value;
  const daysSelect = document.getElementById('days');
  const days = Array.from(daysSelect.selectedOptions).map(o => o.value);

  await fetch('/api/reminders', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, time, days: daysArrayToString(days) })
  });
  form.reset();
  load();
});

// Notifications and scheduling (client-side)
async function ensureNotification() {
  if (!('Notification' in window)) return false;
  if (Notification.permission === 'granted') return true;
  const p = await Notification.requestPermission();
  return p === 'granted';
}

function checkAndNotify() {
  const reminders = window._reminders || [];
  const now = new Date();
  const hhmm = now.toTimeString().slice(0,5);
  const dayMap = ['sun','mon','tue','wed','thu','fri','sat'];
  const today = dayMap[now.getDay()];

  reminders.forEach(r => {
    if (!r.active) return;
    const days = parseDaysString(r.days);
    if (days.length && !days.includes(today)) return;
    // Snooze check
    const snoozeKey = `snooze_${r.id}`;
    const snoozeUntil = parseInt(localStorage.getItem(snoozeKey) || '0', 10);
    if (snoozeUntil && snoozeUntil > Date.now()) return;

    if (r.time === hhmm) {
      // avoid duplicate notifications in same minute
      const key = `notified_${r.id}_${hhmm}`;
      if (sessionStorage.getItem(key)) return;
      sessionStorage.setItem(key, '1');
      if (Notification.permission === 'granted') {
        new Notification('Medicine Reminder', { body: r.title });
      }
      // also trigger audible alarm and modal
      triggerAlarm(r);
    }
  });
}


// Alarm / modal logic
const modal = document.getElementById('alarmModal');
const alarmTitle = document.getElementById('alarmTitle');
const dismissBtn = document.getElementById('dismissBtn');
const snoozeBtn = document.getElementById('snoozeBtn');
window._activeAlarms = {};

function showModal(rem) {
  alarmTitle.textContent = rem.title;
  modal.classList.remove('hidden');
}

function hideModal() {
  modal.classList.add('hidden');
}

async function startBeep(id) {
  try {
    if (!window._audioCtx) window._audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const ctx = window._audioCtx;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.value = 880;
    gain.gain.value = 0.001;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();

    const pulse = () => {
      gain.gain.cancelScheduledValues(ctx.currentTime);
      gain.gain.setValueAtTime(0.001, ctx.currentTime);
      gain.gain.linearRampToValueAtTime(0.18, ctx.currentTime + 0.05);
      gain.gain.linearRampToValueAtTime(0.001, ctx.currentTime + 0.45);
    };

    pulse();
    const interval = setInterval(pulse, 800);

    window._activeAlarms[id] = { osc, gain, interval };
  } catch (e) {
    console.warn('Audio start failed', e);
  }
}

function stopBeep(id) {
  const a = window._activeAlarms[id];
  if (!a) return;
  try {
    clearInterval(a.interval);
    a.gain.gain.cancelScheduledValues(window._audioCtx.currentTime);
    a.gain.gain.setValueAtTime(0.001, window._audioCtx.currentTime);
    a.osc.stop(window._audioCtx.currentTime + 0.05);
  } catch (e) { }
  delete window._activeAlarms[id];
}

function triggerAlarm(rem) {
  initAudioContext();
  if (window._currentAlarmId === rem.id) return;
  window._currentAlarmId = rem.id;
  showModal(rem);
  startBeep(rem.id);

  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification('Medicine Reminder', { body: rem.title });
  }
}

dismissBtn.addEventListener('click', () => {
  const id = window._currentAlarmId;
  if (id) stopBeep(id);
  hideModal();
  window._currentAlarmId = null;
});

snoozeBtn.addEventListener('click', () => {
  const id = window._currentAlarmId;
  if (!id) return;
  // snooze 5 minutes
  const until = Date.now() + 5 * 60 * 1000;
  localStorage.setItem(`snooze_${id}`, String(until));
  stopBeep(id);
  hideModal();
  window._currentAlarmId = null;
});

// Load and start loop
async function refreshAndCheck() {
  await load();
  checkAndNotify();
}

refreshAndCheck();
ensureNotification();
setInterval(refreshAndCheck, 10*1000);
