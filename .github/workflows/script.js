// ==========================================
// 1. SUPABASE CONFIGURATION (Paste Your Keys)
// ==========================================
const SUPABASE_URL = 'YOUR_SUPABASE_PROJECT_URL';
const SUPABASE_ANON_KEY = 'YOUR_SUPABASE_ANON_KEY';
const db = (SUPABASE_URL.startsWith('http')) ? window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY) : null;

// Default sample events (shown until Supabase is connected)
let localEvents = [
  { id: 1, title: 'Annual Math Olympiad 2026', category: 'ongoing', event_date: '2026-12-30', description: 'Open to all departments. Register now!', image_url: '' },
  { id: 2, title: 'Topology & AI Symposium', category: 'upcoming', event_date: '2027-01-15', description: 'Guest lecture on geometric deep learning.', image_url: '' },
  { id: 3, title: 'Pi-Day Exposition 2026', category: 'past', event_date: '2026-03-14', description: 'Archive of our flagship annual exhibition.', image_url: '' }
];

// ==========================================
// 2. THREE.JS 3D BACKGROUND ENGINE
// ==========================================
let scene, camera, renderer, mesh;
function init3D(color = '#00f2fe', shape = 'torusKnot') {
  const container = document.getElementById('three-bg');
  container.innerHTML = '';
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
  renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  container.appendChild(renderer.domElement);

  const geometry = shape === 'icosahedron'
    ? new THREE.IcosahedronGeometry(10, 1)
    : new THREE.TorusKnotGeometry(8, 2.5, 100, 16);
  const material = new THREE.MeshBasicMaterial({ color, wireframe: true });
  mesh = new THREE.Mesh(geometry, material);
  scene.add(mesh);
  camera.position.z = 25;

  function animate() {
    requestAnimationFrame(animate);
    mesh.rotation.x += 0.004;
    mesh.rotation.y += 0.007;
    renderer.render(scene, camera);
  }
  animate();
}

window.addEventListener('resize', () => {
  if (camera && renderer) {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }
});

// ==========================================
// 3. VIEW NAVIGATION & EVENTS RENDERING
// ==========================================
function showView(view) {
  ['home', 'auth', 'admin'].forEach(v => document.getElementById('view-' + v).classList.add('hidden'));
  document.getElementById('view-' + view).classList.remove('hidden');
}

async function loadEvents() {
  let events = localEvents;
  if (db) {
    const { data } = await db.from('events').select('*').order('event_date', { ascending: false });
    if (data && data.length) events = data;
    const { data: cfg } = await db.from('site_config').select('*').single();
    if (cfg) init3D(cfg.theme_color, cfg['3d_shape']);
  }
  ['ongoing', 'upcoming', 'past'].forEach(cat => {
    const grid = document.getElementById('grid-' + cat);
    const filtered = events.filter(e => e.category === cat);
    grid.innerHTML = filtered.length ? filtered.map(ev => `
      <div class="glass-card border border-slate-700 rounded-xl p-4">
        ${ev.image_url ? `<img src="${ev.image_url}" alt="${ev.title}" class="w-full h-44 object-cover rounded-lg mb-3" />` : ''}
        <h3 class="text-xl font-semibold text-cyan-300">${ev.title}</h3>
        <p class="text-xs text-slate-400 mb-2">${ev.event_date}</p>
        <p class="text-sm text-slate-300 mb-4">${ev.description || ''}</p>
        ${cat === 'ongoing' ? `<button onclick="showView('auth')" class="bg-cyan-500 text-black font-bold px-4 py-2 rounded-lg text-sm">Login to Register</button>` : ''}
      </div>
    `).join('') : '<p class="text-slate-400 text-sm">No events in this section yet.</p>';
  });
}

// ==========================================
// 4. CASUAL 8-TILE LOGIC PUZZLE
// ==========================================
let tiles = [1, 2, 3, 4, 5, 6, 7, 0, 8];
function renderPuzzle() {
  const grid = document.getElementById('puzzle-grid');
  grid.innerHTML = tiles.map((t, i) => `
    <button onclick="moveTile(${i})" class="h-16 text-xl font-bold rounded-lg transition ${t === 0 ? 'bg-transparent' : 'bg-purple-600 hover:bg-purple-500'}">
      ${t !== 0 ? t : ''}
    </button>
  `).join('');
  document.getElementById('puzzle-status').textContent = (tiles.join(',') === '1,2,3,4,5,6,7,8,0') ? '🎉 Solved! Great logic!' : '';
}

function moveTile(idx) {
  const empty = tiles.indexOf(0);
  if ([empty - 1, empty + 1, empty - 3, empty + 3].includes(idx)) {
    [tiles[empty], tiles[idx]] = [tiles[idx], tiles[empty]];
    renderPuzzle();
  }
}

function resetPuzzle() {
  tiles = [1, 2, 3, 4, 5, 6, 7, 8, 0].sort(() => Math.random() - 0.5);
  renderPuzzle();
}

// ==========================================
// 5. AUTHENTICATION & ADMIN STUDIO
// ==========================================
function switchAuthTab(tab) {
  ['student', 'forgot', 'admin'].forEach(t => {
    document.getElementById('form-' + t).classList.add('hidden');
    document.getElementById('tab-' + t).className = 'flex-1 py-2 rounded bg-slate-800 text-sm';
  });
  document.getElementById('form-' + tab).classList.remove('hidden');
  document.getElementById('tab-' + tab).className = `flex-1 py-2 rounded ${tab === 'admin' ? 'bg-red-500 text-white' : 'bg-cyan-500 text-black'} font-bold text-sm`;
}

async function handleStudentSignup(e) {
  e.preventDefault();
  const pwd = document.getElementById('stu-pass').value;
  const strong = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/.test(pwd);
  if (!strong) return document.getElementById('auth-status').textContent = 'Use 8+ chars with uppercase, lowercase, number, and symbol (@$!%*?&).';
  if (!db) return document.getElementById('auth-status').textContent = 'Connect your Supabase keys in script.js to enable live registration.';
  const { error } = await db.auth.signUp({
    email: document.getElementById('stu-email').value,
    password: pwd,
    options: { data: { full_name: document.getElementById('stu-name').value } }
  });
  document.getElementById('auth-status').textContent = error ? error.message : 'Account created! Check email to verify.';
}

async function handleForgotPassword(e) {
  e.preventDefault();
  if (!db) return document.getElementById('auth-status').textContent = 'Connect Supabase keys first.';
  const { error } = await db.auth.resetPasswordForEmail(document.getElementById('forgot-email').value);
  document.getElementById('auth-status').textContent = error ? error.message : 'Password reset OTP sent to your email!';
}

async function sendAdminOTP() {
  const contact = document.getElementById('admin-contact').value.trim();
  if (!db) {
    document.getElementById('auth-status').textContent = 'Demo mode: Enter any 6 digits below to preview Admin Studio.';
    return;
  }
  const payload = contact.includes('@') ? { email: contact } : { phone: contact };
  const { error } = await db.auth.signInWithOtp(payload);
  document.getElementById('auth-status').textContent = error ? error.message : 'Personal OTP sent!';
}

async function verifyAdminOTP() {
  const contact = document.getElementById('admin-contact').value.trim();
  const token = document.getElementById('admin-otp').value.trim();
  if (!db) return showView('admin');
  const payload = contact.includes('@')
    ? { email: contact, token, type: 'email' }
    : { phone: contact, token, type: 'sms' };
  const { error } = await db.auth.verifyOtp(payload);
  if (!error) showView('admin');
  else document.getElementById('auth-status').textContent = error.message;
}

async function publishEvent(e) {
  e.preventDefault();
  const title = document.getElementById('ev-title').value;
  const description = document.getElementById('ev-desc').value;
  const category = document.getElementById('ev-cat').value;
  const event_date = document.getElementById('ev-date').value;
  const file = document.getElementById('ev-photo').files[0];

  if (!db) {
    const imgUrl = file ? URL.createObjectURL(file) : '';
    localEvents.unshift({ id: Date.now(), title, description, category, event_date, image_url: imgUrl });
    loadEvents();
    document.getElementById('admin-status').textContent = 'Published in local preview! Connect Supabase to save permanently.';
    return;
  }

  let image_url = '';
  if (file) {
    const fileName = `${Date.now()}-${file.name}`;
    const { error } = await db.storage.from('event-photos').upload(fileName, file);
    if (!error) image_url = db.storage.from('event-photos').getPublicUrl(fileName).data.publicUrl;
  }
  const { error } = await db.from('events').insert([{ title, description, category, event_date, image_url }]);
  document.getElementById('admin-status').textContent = error ? `Denied: ${error.message}` : 'Event published safely!';
  loadEvents();
}

async function update3DTheme() {
  const color = document.getElementById('theme-color').value;
  const shape = document.getElementById('theme-shape').value;
  init3D(color, shape);
  if (db) {
    const { error } = await db.from('site_config').update({ theme_color: color, '3d_shape': shape }).eq('id', 1);
    document.getElementById('admin-status').textContent = error ? `Denied: ${error.message}` : '3D Theme saved globally!';
  } else {
    document.getElementById('admin-status').textContent = '3D Theme updated!';
  }
}

// Initialize App
init3D();
loadEvents();
renderPuzzle();
